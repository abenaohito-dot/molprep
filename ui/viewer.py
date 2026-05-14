"""
viewer.py — Interactive 3D Molecular Viewer
============================================

Renders optimized 3D molecular structures using 3Dmol.js within Streamlit.

3Dmol.js is a WebGL-based molecular viewer that runs entirely in the browser.
We generate a self-contained HTML page with the 3Dmol.js CDN script and the
molecule data inlined, then render it via Streamlit's st.components.v1.html().

This approach avoids stmol (which pulls in ipywidgets and has compatibility
issues with newer Streamlit) and avoids py3Dmol's _make_html() (which
assumes a Jupyter environment).

Visualization styles:
  - Stick:          Bond-centric view, good for seeing connectivity
  - Ball & Stick:   Classic model showing both atoms and bonds
  - Sphere:         Space-filling CPK model showing van der Waals radii

Color scheme uses Jmol convention (CPK-derived):
  C = gray, H = white, O = red, N = blue, S = yellow, etc.
"""

import streamlit as st
import streamlit.components.v1 as components
from rdkit import Chem


def _build_3dmol_html(
    mol_block: str,
    style: str = "stick",
    viewer_height: int = 400,
    background_color: str = "#0A0E14",
) -> str:
    """Build a self-contained HTML page that renders a molecule with 3Dmol.js.

    The HTML loads 3Dmol.js from CDN and creates a viewer with the
    given MOL block data and style configuration. This avoids any
    Python-side dependency on py3Dmol or stmol.

    Args:
        mol_block: V2000/V3000 MOL block string
        style: "stick", "ball_stick", or "sphere"
        viewer_height: Viewer height in pixels
        background_color: CSS color for viewer background
    
    Returns:
        Complete HTML string ready for st.components.v1.html()
    """
    # Escape the MOL block for embedding in JavaScript
    # Replace backslashes first, then newlines and quotes
    escaped_mol = (
        mol_block
        .replace("\\", "\\\\")
        .replace("`", "\\`")
        .replace("${", "\\${")
    )

    # Build the 3Dmol.js style configuration
    if style == "stick":
        style_js = '{stick: {radius: 0.12, colorscheme: "Jmol"}}'
    elif style == "ball_stick":
        style_js = '{stick: {radius: 0.1, colorscheme: "Jmol"}, sphere: {scale: 0.25, colorscheme: "Jmol"}}'
    elif style == "sphere":
        style_js = '{sphere: {colorscheme: "Jmol"}}'
    else:
        style_js = '{stick: {radius: 0.12, colorscheme: "Jmol"}}'

    html = f"""<!DOCTYPE html>
<html>
<head>
    <script src="https://3Dmol.org/build/3Dmol-min.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 0;
            overflow: hidden;
            background: {background_color};
        }}
        #viewer {{
            width: 100%;
            height: {viewer_height}px;
            position: relative;
        }}
    </style>
</head>
<body>
    <div id="viewer"></div>
    <script>
        var viewer = $3Dmol.createViewer("viewer", {{
            backgroundColor: "{background_color}"
        }});
        var molData = `{escaped_mol}`;
        viewer.addModel(molData, "mol");
        viewer.setStyle({{}}, {style_js});
        viewer.zoomTo();
        viewer.render();
    </script>
</body>
</html>"""
    return html


def render_3d_viewer(
    mol: Chem.Mol,
    style: str = "stick",
    viewer_height: int = 400,
    conf_id: int = -1,
    background_color: str = "#0A0E14",
) -> None:
    """Render an interactive 3D view of the molecule.

    Converts the RDKit molecule to a MOL block, builds a self-contained
    HTML page with 3Dmol.js, and renders it in a Streamlit iframe.

    The viewer supports mouse interaction:
      - Left-click + drag: rotate
      - Scroll: zoom
      - Right-click + drag: translate

    Args:
        mol: RDKit molecule with 3D coordinates
        style: "stick", "ball_stick", or "sphere"
        viewer_height: Viewer height in pixels
        conf_id: Conformer ID to display
        background_color: Viewer background (matched to app theme)
    """
    if mol is None or mol.GetNumConformers() == 0:
        st.info("No 3D structure to display. Run optimization first.")
        return

    # Convert molecule to MOL block for 3Dmol.js
    mol_block = Chem.MolToMolBlock(mol, confId=conf_id)

    # Build and render the self-contained HTML viewer
    html = _build_3dmol_html(
        mol_block,
        style=style,
        viewer_height=viewer_height,
        background_color=background_color,
    )
    # components.html() renders in a sandboxed iframe with JS execution.
    # The deprecation warning is cosmetic; this is required for 3Dmol.js.
    components.html(html, height=viewer_height)


def render_viewer_controls() -> str:
    """Render viewer style selector and return selected style.

    Returns one of: "stick", "ball_stick", "sphere"
    """
    style_labels = {
        "stick": "🔗 Stick",
        "ball_stick": "⚛️ Ball & Stick",
        "sphere": "🔵 Space-filling",
    }

    selected = st.selectbox(
        "Viewer style",
        options=list(style_labels.keys()),
        format_func=lambda x: style_labels[x],
        index=1,  # Default to ball & stick
        key="viewer_style",
    )

    return selected
