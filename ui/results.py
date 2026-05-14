"""
results.py — Optimization Results Display
==========================================

Renders the optimization results in a clean, data-focused layout:
  - Energy metric card (kcal/mol)
  - Convergence status badge
  - Molecular properties table (formula, MW, atom counts, SMILES)
  - Force field information
"""

from typing import Optional

import streamlit as st
from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors

from core.optimizer import OptimizationResult


def render_energy_card(result: OptimizationResult) -> None:
    """Display the optimized energy in a styled metric card."""
    if result.energy is not None:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Optimized Energy</div>
            <div class="metric-value">
                {result.energy:.4f}
                <span class="metric-unit">kcal/mol</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    elif result.error:
        st.markdown(f"""
        <div class="metric-card" style="border-color: rgba(239, 68, 68, 0.3);">
            <div class="metric-label">Optimization Error</div>
            <div class="metric-value" style="color: #EF4444; font-size: 0.9rem;">
                {result.error}
            </div>
        </div>
        """, unsafe_allow_html=True)


def render_status_badge(result: OptimizationResult) -> None:
    """Display convergence status as a colored badge."""
    if result.error:
        st.markdown(
            '<span class="status-badge status-error">✗ Error</span>',
            unsafe_allow_html=True
        )
    elif result.converged:
        st.markdown(
            '<span class="status-badge status-converged">✓ Converged</span>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<span class="status-badge status-warning">⚠ Not Converged (max iterations reached)</span>',
            unsafe_allow_html=True
        )


def render_molecule_info(mol: Chem.Mol, result: OptimizationResult) -> None:
    """Display molecular properties in a clean info panel.
    
    Shows:
    - Molecular formula
    - Molecular weight
    - Atom counts (total including H, and heavy atoms)
    - Number of bonds
    - SMILES string
    - Force field used
    """
    if mol is None:
        return
    
    mol_no_h = Chem.RemoveHs(mol)
    formula = rdMolDescriptors.CalcMolFormula(mol)
    mol_weight = Descriptors.ExactMolWt(mol)
    smiles = Chem.MolToSmiles(mol_no_h)
    
    st.markdown('<div class="section-header">Molecule Properties</div>', unsafe_allow_html=True)
    
    info_items = [
        ("Formula", formula),
        ("Mol. Weight", f"{mol_weight:.4f} Da"),
        ("Total Atoms", str(mol.GetNumAtoms())),
        ("Heavy Atoms", str(mol.GetNumHeavyAtoms())),
        ("Bonds", str(mol.GetNumBonds())),
        ("Force Field", result.force_field),
    ]
    
    for label, value in info_items:
        st.markdown(f"""
        <div class="info-row">
            <span class="info-label">{label}</span>
            <span class="info-value">{value}</span>
        </div>
        """, unsafe_allow_html=True)
    
    # SMILES in a separate row (can be long)
    st.markdown(f"""
    <div class="info-row">
        <span class="info-label">SMILES</span>
        <span class="info-value mono" style="font-size: 0.75rem; word-break: break-all;">{smiles}</span>
    </div>
    """, unsafe_allow_html=True)


def render_results(result: OptimizationResult) -> None:
    """Render the complete results panel.
    
    Combines energy card, status badge, and molecule info into
    a cohesive results display.
    """
    if result is None:
        return
    
    render_energy_card(result)
    
    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
    render_status_badge(result)
    
    if result.mol is not None:
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        render_molecule_info(result.mol, result)
