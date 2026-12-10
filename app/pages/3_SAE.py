"""Browse saved SAE feature cards. No checkpoint required."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from lib.presets import asset, load_index, sae_feature, sae_prompt
from lib.ui import footer, page_setup, show_image

page_setup("SAE")
sae = load_index()["sae"]
features = {int(row["id"]): row for row in sae["features"]}
prompts = {row["id"]: row for row in sae["prompts"]}

st.title("Sparse autoencoders")
st.caption(
    "Feature and prompt are paired. An eyes feature is only shown on face close-ups; "
    "the painting feature is only shown on the red-paint prompt."
)

default_fid = int(sae.get("default_feature_id", 38489))
default_pid = sae.get("default_prompt_id", "face")

c1, c2 = st.columns(2)
with c1:
    fid = st.selectbox(
        "SAE feature",
        options=list(features),
        index=list(features).index(default_fid) if default_fid in features else 0,
        format_func=lambda i: f"{i} — {features[i]['description']}",
    )
feat = sae_feature(fid)
compatible = [pid for pid in feat["prompt_ids"] if pid in prompts]
if default_pid not in compatible:
    default_pid = compatible[0]
with c2:
    pid = st.selectbox(
        "Prompt",
        options=compatible,
        index=compatible.index(default_pid),
        format_func=lambda i: f"{prompts[i]['prompt']}  ·  seed {prompts[i]['seed']}",
    )

chosen_prompt = sae_prompt(pid, feat)
edits = feat["edits"][pid]

choice = st.selectbox(
    "Intervention",
    options=["baseline", "suppress", "amplify"],
    index=["baseline", "suppress", "amplify"].index(sae.get("default_strength", "amplify")),
    format_func=lambda i: {
        "baseline": "Baseline",
        "suppress": "Suppressed (feature zeroed)",
        "amplify": "Amplified ×4",
    }[i],
)
edit = edits[choice]

st.markdown(
    f"**Feature `{feat['id']}`** — {feat['description']}. "
    f"Site `{feat['site']}`. Dictionary: {feat['dictionary']}."
)
st.code(chosen_prompt["prompt"], language=None)

left, right = st.columns(2)
with left:
    st.subheader("Baseline")
    show_image(asset(edits["baseline"]["image"]), caption="No feature edit")
with right:
    st.subheader(
        "Baseline"
        if choice == "baseline"
        else ("Suppressed (feature zeroed)" if choice == "suppress" else "Amplified ×4")
    )
    show_image(asset(edit["image"]), caption=edit["note"])

st.subheader("Feature card")
c1, c2, c3 = st.columns(3)
with c1:
    show_image(asset(feat["top_image"]), caption="Top activating image")
with c2:
    show_image(asset(feat["overlay"]), caption="Spatial overlay")
with c3:
    show_image(asset(feat["crop"]), caption="Strongest-region crop")

with st.expander("Temporal profile"):
    show_image(asset(feat["temporal"]), caption=f"Mean activation of feature {feat['id']} across steps")

footer()
