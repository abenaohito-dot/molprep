# MolPrep — Molecular Preprocessing for Computational Chemistry

A lightweight browser-based app for preparing molecular structures for
**Conflex** and **Gaussian** computational chemistry workflows.

**Draw** a molecule in the browser, **optimize** its 3D geometry with MMFF94s,
and **export** the result — all locally, no cloud required.

---

## Features

- ✏️ **Draw molecules** in the browser using the Ketcher 2D editor
- 📁 **Upload structures** from `.mol`, `.sdf`, or `.xyz` files
- 🧪 **Enter SMILES** directly for quick structure input
- ⚡ **MMFF94s optimization** — hydrogen addition, 3D embedding (ETKDGv3), and geometry minimization
- 🔬 **Interactive 3D viewer** — rotate, zoom, and inspect your optimized molecule
- 📄 **Export** optimized structures as `.mol`, `.sdf`, or `.xyz`

## Quick Start

### 1. Install Dependencies

**Recommended: Using conda** (most reliable for RDKit):

```bash
# Create a new environment
conda create -n molprep python=3.11
conda activate molprep

# Install RDKit from conda-forge
conda install -c conda-forge rdkit

# Install remaining packages via pip
pip install streamlit streamlit-ketcher py3Dmol==2.0.0.post2 stmol==0.0.9 pandas numpy
```

**Alternative: Using pip** (if RDKit is already installed):

```bash
pip install -r requirements.txt
```

### 2. Run the App

```bash
cd molprep
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

---

## Usage

### Draw & Optimize Workflow

1. Select **"✏️ Draw (Ketcher)"** in the sidebar
2. Draw your molecule in the Ketcher editor
3. Adjust optimization settings if needed (force field, max iterations)
4. Click **"▶ Optimize Geometry"**
5. View the optimized 3D structure and energy
6. Download the result using the export buttons in the sidebar

### Upload Workflow

1. Select **"📁 Upload File"** in the sidebar
2. Drag and drop a `.mol`, `.sdf`, or `.xyz` file
3. Click **"▶ Optimize Geometry"**
4. Export the optimized structure

### SMILES Input

1. Select **"🧪 SMILES"** in the sidebar
2. Enter a valid SMILES string (e.g., `Cn1c(=O)c2c(ncn2C)n(C)c1=O` for caffeine)
3. Click **"▶ Optimize Geometry"**

---

## Optimization Details

### Force Fields

| Force Field | Best For | Notes |
|-------------|----------|-------|
| **MMFF94s** (default) | Geometry optimization | Better molecular geometries, especially planar N |
| **MMFF94** | Energy comparison | More accurate energetics |

### Pipeline Steps

1. **Sanitize** — validate valence rules and kekulize aromatics
2. **Add H** — convert implicit hydrogens to explicit atoms
3. **3D Embed** — generate initial 3D coordinates using ETKDGv3
4. **Minimize** — optimize geometry with MMFF94s force field
5. **Report** — return energy (kcal/mol) and convergence status

---

## Project Structure

```
molprep/
├── app.py                  # Streamlit entry point
├── requirements.txt        # Python dependencies
├── .streamlit/config.toml  # Dark theme configuration
├── core/
│   ├── io_handler.py       # File I/O (.mol, .sdf, .xyz, SMILES)
│   ├── optimizer.py        # MMFF94s optimization engine
│   └── exporters.py        # Export to .mol, .sdf, .xyz
├── ui/
│   ├── styles.py           # Custom CSS
│   ├── editor.py           # Ketcher 2D editor integration
│   ├── viewer.py           # 3D molecular viewer (py3Dmol)
│   └── results.py          # Energy & molecule info display
└── README.md
```

---

## Future Extensions

The codebase is structured for easy extension. Planned modules:

| Module | Purpose | Status |
|--------|---------|--------|
| `core/conformers.py` | Conformer ensemble generation | Planned |
| `core/gaussian.py` | Gaussian input (.gjf) generation | Planned |
| `core/dp4.py` | DP4+ preprocessing | Planned |
| `core/obabel.py` | Open Babel conversion utilities | Planned |
| `core/nmr.py` | NMR preprocessing workflows | Planned |

---

## Technical Notes

- **RDKit** is the sole chemistry engine — no Open Babel dependency in v1
- **XYZ files** lack bond information. Bonds are reconstructed from 3D geometry using `rdDetermineBonds`, which may not work for exotic bonding (metals, etc.)
- **Ketcher** runs entirely in the browser — no server-side structure editor
- **All processing is local** — no data leaves your machine

---

## Requirements

- Python ≥ 3.9
- RDKit ≥ 2023.09
- See `requirements.txt` for full dependency list

## License

For research use.
