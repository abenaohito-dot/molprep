"""
io_handler.py — Molecular Structure File I/O
=============================================

Handles reading and writing molecular structure files for the MolPrep workflow.

Supported input formats (v1):
  - .mol   (MDL Molfile) — contains 2D/3D coordinates + bond connectivity
  - .sdf   (Structure-Data File) — multi-molecule container with properties
  - SMILES (text string) — 1D molecular representation, 3D must be generated

Note: .xyz import is deferred to a future version because XYZ files lack
bond information, and heuristic bond perception (rdDetermineBonds) can be
unreliable for complex or strained structures.

SDF files can contain multiple molecules — used for batch processing.
All readers return a list of (mol, name) tuples for uniform downstream handling.
"""

import io
import tempfile
import os
from typing import List, Tuple, Optional

from rdkit import Chem
from rdkit.Chem import AllChem, Descriptors, rdMolDescriptors


# ---------------------------------------------------------------------------
# Molecule metadata helper
# ---------------------------------------------------------------------------

def get_mol_info(mol: Chem.Mol) -> dict:
    """Extract basic molecular information for display.

    Returns a dict with formula, molecular weight, atom count, bond count,
    heavy atom count, and SMILES string.
    """
    if mol is None:
        return {}

    # Work with a copy that has implicit Hs for cleaner SMILES
    mol_no_h = Chem.RemoveHs(mol)

    return {
        "formula": rdMolDescriptors.CalcMolFormula(mol),
        "mol_weight": round(Descriptors.ExactMolWt(mol), 4),
        "num_atoms": mol.GetNumAtoms(),
        "num_heavy_atoms": mol.GetNumHeavyAtoms(),
        "num_bonds": mol.GetNumBonds(),
        "smiles": Chem.MolToSmiles(mol_no_h),
    }


# ---------------------------------------------------------------------------
# Readers
# ---------------------------------------------------------------------------

def read_smiles(smiles_str: str, name: str = "molecule") -> List[Tuple[Optional[Chem.Mol], str]]:
    """Parse a SMILES string into an RDKit molecule.

    SMILES is a 1D line notation — no 3D coordinates exist yet.
    The molecule will need 3D embedding before force field optimization.

    Supports multiple SMILES separated by newlines for batch processing.
    """
    results = []
    for i, line in enumerate(smiles_str.strip().splitlines()):
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        # Handle "SMILES name" or "SMILES\tname" format
        parts = line.split()
        smi = parts[0]
        mol_name = parts[1] if len(parts) > 1 else f"{name}_{i+1}" if "\n" in smiles_str else name

        mol = Chem.MolFromSmiles(smi)
        if mol is not None:
            mol.SetProp("_Name", mol_name)
        results.append((mol, mol_name))

    return results


def read_mol_file(file_content: bytes, filename: str = "molecule.mol") -> List[Tuple[Optional[Chem.Mol], str]]:
    """Read a .mol (MDL Molfile) from bytes.

    MOL files contain explicit atom coordinates and bond connectivity.
    They may have 2D or 3D coordinates — we check the dimensionality
    and flag if 3D embedding is needed.
    """
    mol_block = file_content.decode("utf-8", errors="replace")
    mol = Chem.MolFromMolBlock(mol_block, removeHs=False)

    name = filename.rsplit(".", 1)[0]
    if mol is not None:
        prop_name = mol.GetProp("_Name") if mol.HasProp("_Name") else ""
        if prop_name:
            name = prop_name
        else:
            mol.SetProp("_Name", name)

    return [(mol, name)]


def read_sdf_file(file_content: bytes, filename: str = "molecules.sdf") -> List[Tuple[Optional[Chem.Mol], str]]:
    """Read an .sdf (Structure-Data File) which can contain multiple molecules.

    SDF is the standard multi-molecule container format used by most
    cheminformatics tools and databases. Each molecule entry includes
    atom coordinates, bond connectivity, and optional property fields.

    Used for batch processing workflows.
    """
    results = []
    # RDKit's SDMolSupplier can read from a text block
    sdf_text = file_content.decode("utf-8", errors="replace")
    supplier = Chem.SDMolSupplier()
    supplier.SetData(sdf_text, removeHs=False)

    base_name = filename.rsplit(".", 1)[0]

    for i, mol in enumerate(supplier):
        if mol is not None:
            name = mol.GetProp("_Name") if mol.HasProp("_Name") and mol.GetProp("_Name").strip() else f"{base_name}_{i+1}"
            mol.SetProp("_Name", name)
        else:
            name = f"{base_name}_{i+1}_FAILED"
        results.append((mol, name))

    return results


# ---------------------------------------------------------------------------
# Unified reader
# ---------------------------------------------------------------------------

def read_molecule_file(file_content: bytes, filename: str) -> List[Tuple[Optional[Chem.Mol], str]]:
    """Unified reader that dispatches to format-specific readers based on file extension.

    Args:
        file_content: Raw bytes of the uploaded file
        filename: Original filename (used to determine format)

    Returns:
        List of (mol, name) tuples. mol is None if parsing failed.
    """
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    readers = {
        "mol": read_mol_file,
        "sdf": read_sdf_file,
    }

    reader = readers.get(ext)
    if reader is None:
        raise ValueError(f"Unsupported file format: .{ext}. Supported: .mol, .sdf")

    return reader(file_content, filename)


def has_3d_coords(mol: Chem.Mol) -> bool:
    """Check if a molecule has 3D coordinates.

    Molecules from SMILES input or 2D .mol files will not have 3D coords
    and need embedding before force field optimization.
    """
    if mol is None or mol.GetNumConformers() == 0:
        return False

    conf = mol.GetConformer()
    # Check if z-coordinates are all zero (2D structure)
    positions = conf.GetPositions()
    return not all(abs(pos[2]) < 1e-6 for pos in positions)
