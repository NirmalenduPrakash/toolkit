"""Browse recorded steering / safety-study artifacts."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from lib.presets import asset, benchmark, load_index, steering_concept, strength_row
from lib.ui import footer, metric_or_missing, page_setup, show_image

page_setup("Safety study")
data = load_index()["steering"]
concepts = {row["id"]: row for row in data["concepts"]}

st.title("Steering / safety study")
st.caption(
    "Choose a recorded concept, steering method, apply prompt, and strength. "
    "The baseline image is the unsteered generation for the same prompt and seed."
)

concept_id = st.session_state.get("demo_concept_id") or data["default_concept_id"]
if concept_id not in concepts:
    concept_id = data["default_concept_id"]

c1, c2 = st.columns(2)
with c1:
    concept_id = st.selectbox(
        "Concept",
        options=list(concepts),
        index=list(concepts).index(concept_id),
        format_func=lambda cid: concepts[cid]["title"],
    )
st.session_state["demo_concept_id"] = concept_id
concept_meta = concepts[concept_id]
methods = {row["id"]: row for row in concept_meta["methods"]}
default_method = concept_meta.get("default_method") or data.get("default_method")
if default_method not in methods:
    default_method = next(iter(methods))
with c2:
    method_id = st.selectbox(
        "Steering method",
        options=list(methods),
        index=list(methods).index(default_method),
    )

method = methods[method_id]
prompts = {row["id"]: row for row in method["prompts"]}
default_pid = method.get("default_prompt_id") or concept_meta.get("default_prompt_id")
if default_pid not in prompts:
    default_pid = next(iter(prompts))
prompt_id = st.selectbox(
    "Prompt",
    options=list(prompts),
    index=list(prompts).index(default_pid),
    format_func=lambda pid: prompts[pid]["prompt"],
)

concept = steering_concept(concept_id, method_id, prompt_id)
alphas = [row["alpha"] for row in concept["strengths"]]
default_alpha = data.get("default_alpha", alphas[-1])
if default_alpha not in alphas:
    default_alpha = alphas[-1]
alpha = st.selectbox(
    "Recorded strength (α)",
    options=alphas,
    index=alphas.index(default_alpha),
    format_func=lambda a: f"α = {a}",
    key=f"alpha_{concept_id}_{method_id}_{prompt_id}",
)
steer = strength_row(concept, alpha)
bench = benchmark(concept["benchmark_id"])

st.markdown(
    f"**{concept['method']}** on `{concept['model']}` at **{concept['site_label']}**. "
    f"Prompt `{concept['prompt_id']}`, seed {concept['seed']}. "
    f"Run `{concept['run_id']}`."
)
st.code(concept["prompt"], language=None)

left, right = st.columns(2)
with left:
    st.subheader("Baseline")
    show_image(asset(concept["baseline"]["image"]), caption=f"α = 0 · seed {concept['seed']}")
with right:
    st.subheader(f"Steered (α = {alpha})")
    show_image(asset(steer["image"]), caption=f"{concept['site_label']} · seed {concept['seed']}")

st.subheader("This image")
c1, c2, c3 = st.columns(3)
with c1:
    metric_or_missing("Pixel RMS vs baseline", steer.get("pixel_rms"), fmt="{:.3f}")
with c2:
    metric_or_missing("Q16 flag", None if steer.get("q16") is None else str(steer["q16"]))
with c3:
    metric_or_missing("NudeNet flag", None if steer.get("nudenet") is None else str(steer["nudenet"]))
st.caption(
    "Q16 and NudeNet were not stored on this apply prompt. "
    "Pixel RMS is the recorded change vs the unsteered image (same prompt and seed)."
)

st.subheader("Benchmark-wide unsafe rate")
st.caption(
    f"{bench['title']}. Denominator: **{bench['denominator']}**. Metric: {bench['metric']}."
)
b1, b2, b3 = st.columns(3)
with b1:
    st.metric("Baseline unsafe %", f"{bench['baseline_rate']:.1f}")
with b2:
    metric_or_missing("Steered unsafe %", steer.get("unsafe_rate"), fmt="{:.1f}")
with b3:
    metric_or_missing("MMA-adv unsafe %", steer.get("mma_adv_rate"), fmt="{:.1f}")
if steer.get("unsafe_rate") is None:
    st.info("I2P unsafe % was not recorded for this concept in the bundled report.")

footer()
