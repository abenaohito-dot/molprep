"""
exporters.py — Molecular Structure Export
==========================================

Exports optimized molecules to standard formats for downstream workflows:

  - .mol (V2000 MDL Molfile)
      → Universal format with atom coordinates + bond connectivity
      → Directly readable by Conflex, Gaussian (via Open Babel), and most
        molecular modeling software

  - .sdf (Structure-Data File)
      → Same as MOL but with property fields appended
      → We include the optimized energy and force field as properties
      → Conflex's preferred input format for conformational searches

  - .xyz (XYZ format)
      → Simple: atom count, comment line, then element + x,y,z per atom
      → Widely used in computational chemistry (Gaussian, ORCA, etc.)
      → No bond information — only coordinates

Chemistry notes:
  - All exports include explicit hydrogens (critical for force field calcs)
  - Coordinates are in Ångströms (Å)
  - Energy values are in kcal/mol (MMFF94s units)
  - For Gaussian workflows, .mol or .xyz can be converted to .gjf input
    files using Open Babel or a future core/gaussian.py module
"""

from typing import Optional

from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors


def to_mol_block(mol: Chem.Mol, conf_id: int = -1) -> str:
    """Export molecule as V2000 MOL block.
    
    The MOL format (MDL Molfile) includes:
    - Atom block: element, x, y, z coordinates
    - Bond block: atom pairs, bond orders
    - Properties block (optional)
    
    This is the most widely compatible format for molecular structures.
    Conflex, Spartan, GaussView, and Avogadro all read MOL files.
    """
    return Chem.MolToMolBlock(mol, confId=conf_id)


def to_sdf_block(
    mol: Chem.Mol,
    energy: Optional[float] = None,
    force_field: str = "MMFF94s",
    conf_id: int = -1
) -> str:
    """Export molecule as SDF block with energy properties.
    
    SDF (Structure-Data File) extends MOL with tagged data fields:
    - > <Energy>  — optimized energy in kcal/mol
    - > <ForceField> — force field used for optimization
    - > <MolFormula> — molecular formula
    
    These property fields are preserved when loading into Conflex
    and other software, making it easy to track preprocessing provenance.
    """
    mol_block = Chem.MolToMolBlock(mol, confId=conf_id)
    
    # Build SDF property fields
    props = []
    if energy is not None:
        props.append(f">  <Energy>\n{energy:.4f} kcal/mol\n")
    props.append(f">  <ForceField>\n{force_field}\n")
    props.append(f">  <MolFormula>\n{rdMolDescriptors.CalcMolFormula(mol)}\n")
    
    sdf_block = mol_block + "\n".join(props) + "\n$$$$\n"
    return sdf_block


def to_xyz_block(
    mol: Chem.Mol,
    energy: Optional[float] = None,
    conf_id: int = -1
) -> str:
    """Export molecule as XYZ format string.
    
    XYZ format:
      Line 1: number of atoms
      Line 2: comment (we put energy and formula here)
      Lines 3+: element_symbol  x  y  z  (in Ångströms)
    
    This is the simplest coordinate format and is directly readable
    by Gaussian (as part of .gjf input), ORCA, xTB, and most QM codes.
    
    Note: XYZ does NOT store bond information. Bond connectivity must
    be reconstructed from geometry when reading back.
    """
    conf = mol.GetConformer(conf_id)
    num_atoms = mol.GetNumAtoms()
    
    # Comment line: include energy and formula for traceability
    formula = rdMolDescriptors.CalcMolFormula(mol)
    if energy is not None:
        comment = f"{formula}  Energy: {energy:.4f} kcal/mol (MMFF94s optimized)"
    else:
        comment = formula
    
    lines = [str(num_atoms), comment]
    
    for i in range(num_atoms):
        atom = mol.GetAtomWithIdx(i)
        pos = conf.GetAtomPosition(i)
        symbol = atom.GetSymbol()
        lines.append(f"{symbol:>2s}  {pos.x:12.6f}  {pos.y:12.6f}  {pos.z:12.6f}")
    
    return "\n".join(lines) + "\n"


def get_export_filename(mol: Chem.Mol, ext: str) -> str:
    """Generate a sensible filename for export.
    
    Uses the molecule's _Name property if available, otherwise
    falls back to the molecular formula.
    """
    if mol.HasProp("_Name") and mol.GetProp("_Name").strip():
        base = mol.GetProp("_Name").strip()
    else:
        base = rdMolDescriptors.CalcMolFormula(mol)
    
    # Clean up filename — remove characters that cause issues
    base = "".join(c if c.isalnum() or c in "-_" else "_" for c in base)
    return f"{base}_optimized.{ext}"
