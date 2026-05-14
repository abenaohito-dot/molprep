"""
editor.py — Ketcher 2D Molecular Editor Integration
=====================================================

Integrates the EPAM Ketcher molecular editor into Streamlit via the
streamlit-ketcher component. Ketcher provides a browser-based 2D
structure drawing interface similar to ChemDraw or Avogadro's 2D mode.

Workflow:
  1. User draws a molecule in Ketcher (or modifies a pre-loaded one)
  2. Ketcher returns a MOL block (V2000 format) with 2D coordinates
  3. We convert the MOL block to an RDKit Mol object
  4. The Mol is then passed to the optimizer for 3D embedding + MMFF94s

Why Ketcher?
  - Full-featured: rings, chains, stereo, charges, atom labels
  - Open source (Apache 2.0) by EPAM
  - No server required — runs entirely in the browser
  - Returns standard MOL format — direct RDKit compatibility
"""

from typing import Optional

import streamlit as st
from rdkit import Chem


def render_ketcher_editor(
    initial_mol: str = "",
    height: int = 400,
    key: str = "ketcher_editor"
) -> Optional[Chem.Mol]:
    """Render the Ketcher 2D molecular editor and return an RDKit Mol.
    
    Args:
        initial_mol: Initial SMILES or MOL block to load into editor.
                     Empty string shows a blank canvas.
        height: Editor height in pixels (width fills container).
        key: Streamlit widget key for session state.
    
    Returns:
        RDKit Mol object if a valid structure was drawn, None otherwise.
        The returned Mol has 2D coordinates only — needs 3D embedding.
    """
    try:
        from streamlit_ketcher import st_ketcher
    except ImportError:
        st.error(
            "⚠️ `streamlit-ketcher` is not installed. "
            "Run: `pip install streamlit-ketcher`"
        )
        return None
    
    # st_ketcher returns a SMILES string by default.
    # We use molecule_format="MOLFILE" to get a MOL block with coordinates,
    # but SMILES is more reliable for round-tripping with RDKit.
    smiles_output = st_ketcher(
        initial_mol,
        height=height,
        key=key,
    )
    
    if not smiles_output or not smiles_output.strip():
        return None
    
    # Parse the output — st_ketcher returns SMILES by default
    mol = Chem.MolFromSmiles(smiles_output)
    
    if mol is None:
        st.warning("⚠️ Could not parse the drawn structure. Please check your molecule.")
        return None
    
    # Set a name property
    mol.SetProp("_Name", "drawn_molecule")
    
    return mol


def smiles_to_mol(smiles: str) -> Optional[Chem.Mol]:
    """Convert a SMILES string to an RDKit Mol object.
    
    This is a convenience wrapper for the SMILES text input mode.
    Validates the SMILES and returns None with a warning if invalid.
    """
    if not smiles or not smiles.strip():
        return None
    
    smiles = smiles.strip().split()[0]  # Take first token only
    mol = Chem.MolFromSmiles(smiles)
    
    if mol is None:
        st.warning(f"⚠️ Invalid SMILES: `{smiles}`")
        return None
    
    mol.SetProp("_Name", "smiles_input")
    return mol
