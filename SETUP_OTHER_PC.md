# Setting up volumetric-networks on another PC

This copy has all code, results, logs and trained networks. It does **not** include:
- the Python environment (`.venv`): recreate it on the new machine;
- the tissue datasets (PanNuke, Kather), which lived outside the folder in `C:\Users\trbre\data\volnet\`. They are only needed for `tissue/`, which is paused.

Runs that were still going when this copy was made (biped reflex/K=3/hybrid runs, crawler seed 3 and mixed-body runs) have partial logs here.

## Setup (PowerShell, in this folder)
```
python -m venv .venv
.venv\Scripts\activate
pip install numpy scipy matplotlib imageio imageio-ffmpeg "gymnasium[mujoco]>=1.0"
pip install torch --index-url https://download.pytorch.org/whl/cu121   # with an NVIDIA GPU; plain `pip install torch` otherwise
# only for tissue/: pip install scikit-image scikit-learn huggingface_hub pyarrow
```

The crawler (`walk/crawl.py`, `walk/crawl_es.py`, `walk/crawl_anim.py`) needs only numpy (and imageio for GIFs), so it runs anywhere.
See CLAUDE.md, LOG.md and REVIEW.md for the full context.
