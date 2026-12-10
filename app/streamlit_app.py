"""DreamReader demo home: browse saved experiments on CPU."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from lib.presets import STATIC
from lib.ui import footer, page_setup

page_setup("DreamReader")

SHOTS = STATIC / "screenshots"

st.title("DreamReader")
st.markdown(
    "##### Browse saved interpretability experiments. "
    "Every control loads an existing artifact — no training, generation, or LLM."
)
st.markdown(
    "Companion demo for "
    "[DreamReader: An Interpretability Toolkit for Text-to-Image Models]"
    "(https://arxiv.org/abs/2603.13299). "
    "Source on "
    "[GitHub](https://github.com/Social-AI-Studio/T2I_Interp_toolkit)."
)

c1, c2, c3 = st.columns(3)
with c1:
    if st.button(
        "Explore the safety study",
        type="primary",
        width="stretch",
        help="Open recorded ActAdd strengths on I2P. Default: Toward happy.",
    ):
        st.session_state["demo_concept_id"] = "glasses"
        st.switch_page("pages/1_Safety_study.py")
with c2:
    if st.button(
        "Inspect an agent investigation",
        width="stretch",
        help="Open the exported business-suit interaction report (seq-126).",
    ):
        st.switch_page("pages/5_Agent_investigation.py")
with c3:
    if st.button(
        "Spectacles recipe (saved)",
        width="stretch",
        help="Optional saved LoReFT spectacles example from the paper. Not a live run.",
    ):
        st.session_state["demo_concept_id"] = "glasses"
        st.switch_page("pages/1_Safety_study.py")

st.caption(
    "The spectacles control opens the saved **Add glasses** ActAdd pair "
    "(office lobby, seed 42). Live LoReFT training is not available in this demo."
)

st.divider()
st.subheader("How a DreamReader experiment works")
st.caption("Every workflow follows the same four steps (paper, Figure 1). This demo is step 4 only.")

steps = [
    ("1. Configure", "YAML or API. Pick model, dataset, layers, prompts."),
    ("2. Execute", "CLI or ExperimentService. GPU work happens here."),
    ("3. Workflow", "Localisation, Steering, Stitching, or SAE."),
    ("4. Report", "This demo: side-by-side images, metrics, and an agent log."),
]
cols = st.columns(4)
for col, (title, body) in zip(cols, steps, strict=True):
    with col:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.caption(body)

st.divider()
st.subheader("The four workflows")
st.caption("Click a card to inspect recorded outputs.")


def _workflow_card(*, title: str, blurb: str, image: Path, caption: str, page: str, key: str, primary: bool = False) -> None:
    with st.container(border=True):
        st.markdown(f"### {title}")
        st.markdown(blurb)
        if image.exists():
            st.image(str(image), caption=caption, width="stretch")
        if st.button(f"Open {title}", key=key, type="primary" if primary else "secondary", width="stretch"):
            st.switch_page(page)


c1, c2 = st.columns(2)
with c1:
    _workflow_card(
        title="Steering / safety study",
        blurb="Recorded ActAdd strengths on I2P. Choose a concept and α; the baseline stays fixed.",
        image=SHOTS / "steer.jpg",
        caption="Saved ActAdd pair (not a live run)",
        page="pages/1_Safety_study.py",
        key="open_steer",
        primary=True,
    )
    _workflow_card(
        title="Stitching",
        blurb="SD 1.5 → SDXL Procrustes map of an ActAdd edit. Default: toward woman. Switch concept, map, prompt, or site (including up/ff).",
        image=SHOTS / "stitch.jpg",
        caption="Mapper-stitched generation (saved)",
        page="pages/4_Stitching.py",
        key="open_stitch",
    )
with c2:
    _workflow_card(
        title="Localisation",
        blurb="Zero one head during a glasses steer. Q16 on baseline vs steered vs ablated is for this image, not the I2P rate.",
        image=SHOTS / "localisation.jpg",
        caption="Head ablation (saved)",
        page="pages/2_Localisation.py",
        key="open_loc",
    )
    _workflow_card(
        title="Sparse autoencoders",
        blurb="Paired feature and prompt: eyes on a face close-up, painting feature on red paint. No SAE checkpoint.",
        image=SHOTS / "sae.jpg",
        caption="Feature modulation (saved)",
        page="pages/3_SAE.py",
        key="open_sae",
    )

st.divider()
st.subheader("Agent investigation")
st.markdown(
    "The **business-suit** study is a real ExperimentService export "
    "(`intx_232f5daf369b`, seq-126). Open it to see why a prediction is "
    "**inconclusive** when per-image scores are not linked to DreamReader records."
)
if st.button("Open the agent report", type="primary"):
    st.switch_page("pages/5_Agent_investigation.py")

st.divider()
st.caption(
    "DreamReader is a research toolkit. Interpretability results are approximate. "
    "Read the paper's Ethics Statement before using outputs to make claims about individuals or groups."
)
footer()
