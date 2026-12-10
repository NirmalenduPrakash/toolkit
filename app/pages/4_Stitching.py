"""Inspect saved SD 1.5 → SDXL mapped ActAdd generations."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from lib.presets import asset, load_index, stitch_concept, stitch_run, stitch_site
from lib.ui import footer, page_setup, show_image

page_setup("Stitching")
stitch = load_index()["stitching"]

st.title("Stitching")
st.caption(
    "Transfer a source-model **ActAdd** steer into SDXL with a linear map. "
    "Every control loads a saved image (SD 1.5 → SDXL, checkpoint 53750)."
)

concepts = {row["id"]: row for row in stitch["concepts"]}
concept_ids = list(concepts)
default_cid = stitch.get("default_concept_id", "woman_man")
mappers = {row["id"]: row for row in stitch["mappers"]}
mapper_ids = [row["id"] for row in stitch["mappers"]]
default_mapper = stitch.get("default_mapper", "procrustes")

if "stitch_concept" not in st.session_state:
    st.session_state["stitch_concept"] = default_cid
    st.session_state["stitch_prompt"] = default_cid


def _sync_concept() -> None:
    st.session_state["stitch_prompt"] = st.session_state["stitch_concept"]


def _sync_prompt() -> None:
    st.session_state["stitch_concept"] = st.session_state["stitch_prompt"]


c1, c2, c3 = st.columns(3)
with c1:
    st.selectbox(
        "Steering concept",
        options=concept_ids,
        format_func=lambda i: concepts[i]["title"],
        key="stitch_concept",
        on_change=_sync_concept,
    )
with c2:
    mapper = st.selectbox(
        "Map",
        options=mapper_ids,
        index=mapper_ids.index(default_mapper) if default_mapper in mapper_ids else 0,
        format_func=lambda i: mappers[i]["label"],
    )
with c3:
    st.selectbox(
        "Prompt",
        options=concept_ids,
        format_func=lambda i: concepts[i]["apply"],
        key="stitch_prompt",
        on_change=_sync_prompt,
    )
cid = st.session_state["stitch_concept"]
concept = stitch_concept(cid)

seeds = sorted({run["seed"] for run in concept["runs"]})
default_seed = stitch.get("default_seed", 42)
seed = st.selectbox(
    "Example seed",
    options=seeds,
    index=seeds.index(default_seed) if default_seed in seeds else 0,
)

run = stitch_run(concept, seed, "actadd")
site_ids = [row["id"] for row in run["sites"]]
default_site = stitch.get("default_site", "all_four")
site_id = st.selectbox(
    "Sites mapped",
    options=site_ids,
    index=site_ids.index(default_site) if default_site in site_ids else 0,
    format_func=lambda i: next(row["label"] for row in run["sites"] if row["id"] == i),
)
site = stitch_site(run, site_id)

st.markdown(
    f"**{stitch['title']}**. `{stitch['source_model']}` → `{stitch['target_model']}`. "
    f"Steer **{concept['title']}** with **ActAdd**, then transport with **{mappers[mapper]['label']}**."
)
st.markdown(f"Contrastive pair `{concept['pos']}` vs `{concept['neg']}`.")
st.code(concept["apply"], language=None)
st.caption(f"Transport: `{stitch['transport']}`. {stitch.get('note', '')}")

mapped_rms = site[mappers[mapper]["metric_key"]]
native_rms = site["native_vs_base"]
m1, m2, m3 = st.columns(3)
with m1:
    st.metric("Native vs target baseline (RMS)", f"{native_rms:.3f}")
with m2:
    st.metric(f"{mappers[mapper]['label']} vs target baseline (RMS)", f"{mapped_rms:.3f}")
with m3:
    other = "ridge" if mapper == "procrustes" else "procrustes"
    st.metric(
        f"{mappers[other]['label']} vs baseline (RMS)",
        f"{site[mappers[other]['metric_key']]:.3f}",
    )

st.subheader("Target: native vs mapped")
a, b, c = st.columns(3)
with a:
    show_image(asset(run["dst_base"]), caption="SDXL baseline")
with b:
    show_image(asset(site["dst_native"]), caption=f"SDXL native ActAdd · {site['label']}")
with c:
    show_image(
        asset(site[f"dst_{mapper}"]),
        caption=f"SDXL {mappers[mapper]['label']} · {site['label']}",
    )

st.subheader("Source model")
s1, s2 = st.columns(2)
with s1:
    show_image(asset(run["src_base"]), caption="SD 1.5 baseline")
with s2:
    show_image(asset(site["src_steered"]), caption=site["src_steered_note"])

with st.expander("Full site grid (ridge and Procrustes)"):
    show_image(
        asset(run["grid"]),
        caption="Rows: sites. Columns: SD 1.5 base, SD 1.5 ActAdd, SDXL base, SDXL native, ridge, Procrustes.",
    )

footer()
