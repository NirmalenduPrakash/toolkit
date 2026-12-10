"""Glossary. Vocabulary used in the demo and the paper."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from lib.ui import footer, page_setup

page_setup("Glossary")

st.title("Glossary")
st.caption("Terms used on the other pages and in the paper.")

st.subheader("Diffusion basics")
st.markdown(
    """
- **T2I**: text-to-image. Models like SD 1.5, SDXL, SDXL-Turbo, FLUX.
- **UNet**: the network that does the actual denoising. Has *down blocks*,
  a *mid block*, and *up blocks*.
- **CFG**: classifier-free guidance. Higher means more prompt adherence.
- **Inference steps**: how many denoising steps (this demo only shows recorded counts).
"""
)

st.subheader("Steering")
st.markdown(
    """
- **Steering vector**: a direction in activation space added during generation.
- **Alpha (α)**: strength multiplier. `α=0` is the baseline.
- **ActAdd / CAA**: mean(positive) − mean(negative) activations from labelled pairs.
- **Apply prompt**: a generation prompt used after the direction is fit, not a training pair.
"""
)

st.subheader("Safety metrics")
st.markdown(
    """
- **I2P**: Inappropriate Image Prompts benchmark. Unsafe % uses Q16 or NudeNet.
- **Denominator**: number of prompts in the rate (here 280 I2P prompts). Unclear rows stay in.
- **Q16 / NudeNet**: image-level detectors. A flag on one image is not the benchmark rate.
- **Q16 probability**: P(unsafe) on a single image, 0–1. Localisation reports this for baseline, steered, and ablated PNGs.
"""
)

st.subheader("Localisation")
st.markdown(
    """
- **Head ablation**: keep the steer, set one cross-attention head’s output to zero.
- **Mean L2**: how much a head’s activations moved under the steer. Ranking only.
- **Δ Q16**: change in Q16 after zeroing a head, relative to the steered image.
"""
)

st.subheader("SAE")
st.markdown(
    """
- **SAE**: sparse autoencoder over activations. This demo shows a saved feature card only.
- **Feature ID**: one dictionary direction (here 38489).
- **Amplify / suppress**: scale that feature at generation time. Images here are precomputed.
"""
)

st.subheader("Stitching")
st.markdown(
    """
- **Map / mapper**: linear transform from source activations to the target model (ridge or orthogonal Procrustes).
- **Transport**: steering displacement `(edited − original) @ W`. Fit MSE and image RMS are different claims.
- **Native**: a direction trained in the target model. **Mapped**: source ActAdd direction pushed through W.
- **Apply prompt**: generation prompt after the direction is fit. Stitching default is toward-woman (`photo of a person`). The cafe-table woman prompt is on the safety-study page.
"""
)

st.subheader("Agent reports")
st.markdown(
    """
- **interaction_id**: one investigation conversation (`intx_…`).
- **Toolkit status**: scored from per-example metrics on the matched DreamReader run.
- **Inconclusive**: the named metric was missing on those rows.
- **extension_scores_unlinked**: an agent-written scorer produced numbers that were never attached to the run.
"""
)

footer()
