"""
optimizer.py — Molecular Geometry Optimization Engine
=====================================================

Implements the core computational chemistry workflow:

  1. Add explicit hydrogens
     → Force fields require all H atoms to be explicit for accurate
       energy calculation. RDKit's Chem.AddHs() converts implicit H
       notation to explicit atoms with coordinates.

  2. Generate 3D coordinates (embedding)
     → Uses the ETKDG (Experimental-Torsion Knowledge Distance Geometry)
       algorithm, specifically ETKDGv3, which incorporates:
       - Torsion angle preferences from crystal structure data
       - Small ring conformational preferences
       - Improved macrocycle handling
     → This gives a reasonable starting geometry for optimization.

  3. MMFF94s force field optimization
     → MMFF94s ("static") is a variant of the Merck Molecular Force Field
       optimized for producing better molecular geometries, especially:
       - Planar nitrogen groups (amides, nitro groups)
       - Better torsional parameters
     → The alternative MMFF94 prioritizes accurate energetics.
     → For Conflex/Gaussian preprocessing, MMFF94s is generally preferred
       because we want good starting geometries, not final energies.

  4. Energy minimization
     → Iteratively adjusts atom positions to find the nearest local
       energy minimum on the potential energy surface.
     → Returns the final energy in kcal/mol.

Usage:
    mol = Chem.MolFromSmiles("CCO")
    result = prepare_and_optimize(mol, force_field="MMFF94s")
    print(f"Energy: {result['energy']:.2f} kcal/mol")
"""

from dataclasses import dataclass
from typing import Optional

from rdkit import Chem
from rdkit.Chem import AllChem


@dataclass
class OptimizationResult:
    """Container for optimization output."""
    mol: Optional[Chem.Mol]      # Optimized molecule (with 3D coords + explicit H)
    energy: Optional[float]       # Final energy in kcal/mol
    converged: bool               # Whether minimization converged within max_iters
    num_atoms: int                # Total atom count (including H)
    force_field: str              # Force field variant used
    error: Optional[str] = None  # Error message if something went wrong


def add_hydrogens(mol: Chem.Mol) -> Chem.Mol:
    """Add explicit hydrogens to the molecule.
    
    Hydrogens are critical for force field calculations because:
    - Bond angles and torsions involving H affect geometry
    - Van der Waals interactions with H matter for conformer energy
    - MMFF94s parameterization assumes all-atom representation
    
    Returns a new molecule with explicit H atoms.
    """
    return Chem.AddHs(mol)


def embed_3d(mol: Chem.Mol, seed: int = 42) -> bool:
    """Generate initial 3D coordinates using ETKDGv3.
    
    ETKDGv3 (Experimental-Torsion Knowledge Distance Geometry v3) is
    RDKit's best method for generating 3D coordinates. It uses:
    - Experimentally-derived torsion angle preferences
    - Distance bounds from connectivity
    - Random coordinate generation followed by distance geometry refinement
    
    The seed ensures reproducibility. Returns True if embedding succeeded.
    """
    params = AllChem.ETKDGv3()
    params.randomSeed = seed
    # useSmallRingTorsions improves ring conformations
    params.useSmallRingTorsions = True
    
    status = AllChem.EmbedMolecule(mol, params)
    # status == -1 means embedding failed (usually very constrained molecules)
    return status != -1


def optimize_geometry(
    mol: Chem.Mol,
    force_field: str = "MMFF94s",
    max_iters: int = 500,
    conf_id: int = -1
) -> tuple:
    """Run force field geometry optimization.
    
    Performs energy minimization by iteratively adjusting atom positions
    to reduce the potential energy. Stops when either:
    - The energy gradient falls below the convergence threshold, OR
    - max_iters iterations are reached
    
    Args:
        mol: Molecule with 3D coordinates and explicit H
        force_field: "MMFF94s" (better geometries) or "MMFF94" (better energies)
        max_iters: Maximum optimization steps (500 is usually sufficient)
        conf_id: Conformer ID to optimize (-1 = default/only conformer)
    
    Returns:
        (converged: bool, energy: float or None)
        
    Chemistry note:
        MMFF94s modifies torsional parameters around sp2 centers to enforce
        planarity. This is why it produces better geometries for drug-like
        molecules and natural products containing amide/ester groups.
    """
    # Get MMFF properties — this analyzes atom types and sets up force field
    mp = AllChem.MMFFGetMoleculeProperties(mol, mmffVariant=force_field)
    if mp is None:
        # Force field parameterization failed — molecule contains atom types
        # not covered by MMFF (e.g., exotic metals, unusual valences)
        return False, None
    
    ff = AllChem.MMFFGetMoleculeForceField(mol, mp, confId=conf_id)
    if ff is None:
        return False, None
    
    # Run minimization. Returns 0 if converged, 1 if max_iters reached.
    convergence_status = ff.Minimize(maxIts=max_iters)
    converged = (convergence_status == 0)
    
    # Calculate final energy at the optimized geometry
    energy = ff.CalcEnergy()
    
    return converged, energy


def get_energy(
    mol: Chem.Mol,
    force_field: str = "MMFF94s",
    conf_id: int = -1
) -> Optional[float]:
    """Calculate MMFF energy without optimization.
    
    Useful for computing single-point energy at a given geometry
    (e.g., after loading from a file).
    
    Returns energy in kcal/mol, or None if force field setup fails.
    """
    mp = AllChem.MMFFGetMoleculeProperties(mol, mmffVariant=force_field)
    if mp is None:
        return None
    
    ff = AllChem.MMFFGetMoleculeForceField(mol, mp, confId=conf_id)
    if ff is None:
        return None
    
    return ff.CalcEnergy()


def prepare_and_optimize(
    mol: Chem.Mol,
    force_field: str = "MMFF94s",
    max_iters: int = 500,
    seed: int = 42
) -> OptimizationResult:
    """Full preprocessing pipeline: H addition → 3D embed → optimize.
    
    This is the main entry point for the MolPrep workflow.
    Takes a molecule in any state (SMILES-derived, 2D, or 3D) and
    produces an optimized 3D structure ready for Conflex/Gaussian.
    
    The pipeline:
      1. Sanitize the molecule (check valence, kekulize, etc.)
      2. Add explicit hydrogens
      3. Generate 3D coordinates with ETKDGv3
      4. Optimize geometry with MMFF94s (or MMFF94)
      5. Return the optimized structure with energy
    
    Args:
        mol: Input RDKit molecule (can be 2D or have no coordinates)
        force_field: "MMFF94s" or "MMFF94"
        max_iters: Maximum optimization iterations
        seed: Random seed for reproducible 3D embedding
    
    Returns:
        OptimizationResult with the optimized molecule, energy, and status
    """
    if mol is None:
        return OptimizationResult(
            mol=None, energy=None, converged=False,
            num_atoms=0, force_field=force_field,
            error="Invalid molecule (None)"
        )
    
    try:
        # Step 1: Sanitize — check valence rules, kekulize aromatic systems
        Chem.SanitizeMol(mol)
    except Exception as e:
        return OptimizationResult(
            mol=None, energy=None, converged=False,
            num_atoms=0, force_field=force_field,
            error=f"Sanitization failed: {str(e)}"
        )
    
    # Step 2: Add explicit hydrogens
    mol = add_hydrogens(mol)
    num_atoms = mol.GetNumAtoms()
    
    # Step 3: Generate 3D coordinates
    success = embed_3d(mol, seed=seed)
    if not success:
        # Embedding can fail for highly constrained or unusual topologies.
        # Try again with random coordinates as fallback.
        params = AllChem.ETKDGv3()
        params.randomSeed = seed
        params.useRandomCoords = True
        status = AllChem.EmbedMolecule(mol, params)
        if status == -1:
            return OptimizationResult(
                mol=None, energy=None, converged=False,
                num_atoms=num_atoms, force_field=force_field,
                error="3D embedding failed — molecule may be too constrained"
            )
    
    # Step 4: Optimize geometry with force field
    converged, energy = optimize_geometry(mol, force_field, max_iters)
    
    if energy is None:
        return OptimizationResult(
            mol=mol, energy=None, converged=False,
            num_atoms=num_atoms, force_field=force_field,
            error="Force field setup failed — unsupported atom types for MMFF"
        )
    
    return OptimizationResult(
        mol=mol,
        energy=round(energy, 4),
        converged=converged,
        num_atoms=num_atoms,
        force_field=force_field
    )
