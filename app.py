"""
MolPrep — Molecular Preprocessing for Computational Chemistry
==============================================================

A lightweight browser-based tool for preparing molecular structures
for Conflex and Gaussian workflows.

Workflow:
  1. Draw molecule in Ketcher  OR  upload .mol/.sdf  OR  enter SMILES
  2. Click "Optimize" to run the preprocessing pipeline:
     a. Add explicit hydrogens (required for force field)
     b. Generate 3D coordinates using ETKDGv3 distance geometry
     c. Optimize geometry with MMFF94s force field
  3. View the optimized 3D structure in an interactive viewer
  4. Export the optimized structure as .mol, .sdf, or .xyz

Launch:
    streamlit run app.py
"""

import streamlit as st
from rdkit import Chem

# ── Local modules ──
from ui.styles import apply_custom_css
from ui.editor import render_ketcher_editor, smiles_to_mol
from ui.viewer import render_3d_viewer, render_viewer_controls
from ui.results import render_results
from core.io_handler import read_molecule_file, get_mol_info
from core.optimizer import prepare_and_optimize, OptimizationResult
from core.exporters import to_mol_block, to_sdf_block, to_xyz_block, get_export_filename


# =====================================================================
# Page Configuration
# =====================================================================

st.set_page_config(
    page_title="MolPrep",
    page_icon="⚗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_custom_css()


# =====================================================================
# Session State Initialization
# =====================================================================

if "input_mol" not in st.session_state:
    st.session_state.input_mol = None         # RDKit Mol from input (pre-optimization)
if "opt_result" not in st.session_state:
    st.session_state.opt_result = None         # OptimizationResult after pipeline
if "mol_name" not in st.session_state:
    st.session_state.mol_name = "molecule"     # Name for export filenames


# =====================================================================
# Sidebar
# =====================================================================

with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 0.5rem 0 1rem 0;">
        <span style="font-size: 2rem;">⚗️</span>
        <div style="font-size: 1.1rem; font-weight: 600; color: #E2E8F0; margin-top: 0.25rem;">MolPrep</div>
        <div style="font-size: 0.7rem; color: #64748B;">Molecular Preprocessing</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="section-header">Input</div>', unsafe_allow_html=True)
    
    input_mode = st.radio(
        "Input method",
        ["✏️ Draw (Ketcher)", "📁 Upload File", "🧪 SMILES"],
        label_visibility="collapsed",
        key="input_mode",
    )
    
    # ── Optimization Settings ──
    st.markdown('<div class="section-header">Optimization</div>', unsafe_allow_html=True)
    
    force_field = st.selectbox(
        "Force field",
        ["MMFF94s", "MMFF94"],
        index=0,
        help=(
            "MMFF94s produces better molecular geometries "
            "(preferred for Conflex/Gaussian input). "
            "MMFF94 gives more accurate energies."
        ),
        key="force_field",
    )
    
    max_iters = st.slider(
        "Max iterations",
        min_value=100,
        max_value=2000,
        value=500,
        step=100,
        help="Maximum steps for energy minimization. 500 is sufficient for most molecules.",
        key="max_iters",
    )
    
    # ── Export Section (only after optimization) ──
    if st.session_state.opt_result is not None and st.session_state.opt_result.mol is not None:
        result = st.session_state.opt_result
        opt_mol = result.mol
        
        st.markdown('<div class="section-header">Export</div>', unsafe_allow_html=True)
        
        # .mol export
        mol_data = to_mol_block(opt_mol)
        st.download_button(
            label="📄 Download .mol",
            data=mol_data,
            file_name=get_export_filename(opt_mol, "mol"),
            mime="chemical/x-mdl-molfile",
            key="dl_mol",
        )
        
        # .sdf export (includes energy as property)
        sdf_data = to_sdf_block(opt_mol, energy=result.energy, force_field=result.force_field)
        st.download_button(
            label="📄 Download .sdf",
            data=sdf_data,
            file_name=get_export_filename(opt_mol, "sdf"),
            mime="chemical/x-mdl-sdfile",
            key="dl_sdf",
        )
        
        # .xyz export
        xyz_data = to_xyz_block(opt_mol, energy=result.energy)
        st.download_button(
            label="📄 Download .xyz",
            data=xyz_data,
            file_name=get_export_filename(opt_mol, "xyz"),
            mime="chemical/x-xyz",
            key="dl_xyz",
        )
    
    # ── Footer ──
    st.markdown("---")
    st.markdown(
        '<div style="font-size: 0.65rem; color: #475569; text-align: center;">'
        'MolPrep v1.0<br/>RDKit + Streamlit<br/>Local execution only'
        '</div>',
        unsafe_allow_html=True,
    )


# =====================================================================
# Main Area
# =====================================================================

# ── Header ──
st.markdown("""
<div class="app-header">
    <h1>⚗️ MolPrep</h1>
    <div class="subtitle">Molecular preprocessing for Conflex & Gaussian workflows</div>
</div>
""", unsafe_allow_html=True)


# ── Input Area ──
input_mol = None

if input_mode == "✏️ Draw (Ketcher)":
    st.markdown('<div class="section-header">Draw Molecule</div>', unsafe_allow_html=True)
    input_mol = render_ketcher_editor(height=400)

elif input_mode == "📁 Upload File":
    st.markdown('<div class="section-header">Upload Structure File</div>', unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Upload .mol or .sdf",
        type=["mol", "sdf"],
        key="file_uploader",
        help="Drag and drop a molecular structure file here.",
    )
    
    if uploaded_file is not None:
        try:
            file_bytes = uploaded_file.read()
            molecules = read_molecule_file(file_bytes, uploaded_file.name)
            
            if molecules:
                # For v1, take the first molecule from the file
                mol, name = molecules[0]
                if mol is not None:
                    input_mol = mol
                    st.session_state.mol_name = name
                    
                    if len(molecules) > 1:
                        st.info(
                            f"📦 File contains {len(molecules)} molecules. "
                            f"Using the first one: **{name}**. "
                            f"(Batch processing coming in v2.)"
                        )
                else:
                    st.error(f"❌ Failed to parse molecule from `{uploaded_file.name}`.")
        except Exception as e:
            st.error(f"❌ Error reading file: {str(e)}")

elif input_mode == "🧪 SMILES":
    st.markdown('<div class="section-header">Enter SMILES</div>', unsafe_allow_html=True)
    
    smiles_input = st.text_input(
        "SMILES string",
        placeholder="e.g., Cn1c(=O)c2c(ncn2C)n(C)c1=O  (caffeine)",
        key="smiles_input",
        help="Enter a valid SMILES string. The molecule will be built from scratch.",
    )
    
    if smiles_input:
        input_mol = smiles_to_mol(smiles_input)
        if input_mol:
            st.session_state.mol_name = smiles_input[:30]


# ── Store input molecule in session state ──
if input_mol is not None:
    st.session_state.input_mol = input_mol


# ── Optimize Button ──
st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

col_btn_l, col_btn_c, col_btn_r = st.columns([1, 2, 1])
with col_btn_c:
    optimize_clicked = st.button(
        "▶  Optimize Geometry",
        type="primary",
        use_container_width=True,
        disabled=(st.session_state.input_mol is None),
        key="optimize_btn",
    )

if optimize_clicked and st.session_state.input_mol is not None:
    with st.spinner("⏳ Running optimization pipeline..."):
        # Run the full pipeline:
        #   1. Add explicit H
        #   2. 3D embedding (ETKDGv3)
        #   3. MMFF94s (or MMFF94) geometry optimization
        result = prepare_and_optimize(
            st.session_state.input_mol,
            force_field=force_field,
            max_iters=max_iters,
        )
        st.session_state.opt_result = result
        st.rerun()


# ── Results Area ──
if st.session_state.opt_result is not None:
    result = st.session_state.opt_result
    
    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
    
    if result.mol is not None and result.mol.GetNumConformers() > 0:
        col_viewer, col_results = st.columns([3, 2], gap="large")
        
        with col_viewer:
            st.markdown('<div class="section-header">3D Structure</div>', unsafe_allow_html=True)
            viewer_style = render_viewer_controls()
            render_3d_viewer(
                result.mol,
                style=viewer_style,
                viewer_height=420,
            )
        
        with col_results:
            st.markdown('<div class="section-header">Results</div>', unsafe_allow_html=True)
            render_results(result)
    else:
        # Optimization failed — show error in full width
        render_results(result)


# ── Input molecule info (below everything, collapsed) ──
if st.session_state.input_mol is not None and st.session_state.opt_result is None:
    with st.expander("📋 Input molecule info", expanded=False):
        info = get_mol_info(st.session_state.input_mol)
        if info:
            for key, val in info.items():
                st.markdown(f"**{key}**: `{val}`")
