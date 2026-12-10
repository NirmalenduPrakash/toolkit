"""Open a saved ExperimentService interaction report."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from lib.html import inline_local_images
from lib.presets import STATIC, asset, load_index
from lib.ui import footer, page_setup, show_image

page_setup("Agent investigation")
agent = load_index()["agent"]
root = STATIC

st.title("Agent investigation")
st.caption(
    f"Exported snapshot `{agent['id']}` · study `{agent['study_id']}` · "
    f"through seq {agent['through_seq']} · {agent['renderer']}. "
    "This is a paper result, not an illustrative mock."
)
st.markdown(f"**{agent['title']}**")

report = json.loads((root / agent["report_json"]).read_text())
view = st.radio(
    "View",
    options=["HTML report", "Standardized report", "Interaction log", "Paper excerpt"],
    horizontal=True,
)

st.subheader("Matched CAA example (eval_canon_s1001, seed 1001)")
st.caption("Same prompt and seed. Images are copied from the seq-126 export.")
g1, g2, g3 = st.columns(3)
with g1:
    show_image(asset("artifacts/steering/suit/baseline_s1001.png"), caption="Baseline")
with g2:
    show_image(asset("artifacts/steering/suit/caa_a30_s1001.png"), caption="CAA +30")
with g3:
    show_image(asset("artifacts/steering/suit/caa_a50_s1001.png"), caption="CAA +50")

if view == "Standardized report":
    st.subheader("What was tested?")
    st.write(report.get("question") or "")
    results = report.get("results") or []
    if results:
        latest = results[-1]
        st.markdown(f"Hypothesis `{latest.get('hypothesis_id')}` v{latest.get('version')}")
        rows = []
        for pred in latest.get("predictions") or []:
            rows.append(
                {
                    "Prediction": pred.get("id"),
                    "Condition": pred.get("condition_label"),
                    "Metric": pred.get("metric"),
                    "Toolkit status": pred.get("toolkit_status"),
                    "Evaluation status": pred.get("evaluation_status"),
                    "Observed": pred.get("observed_display"),
                }
            )
        st.dataframe(rows, width="stretch", hide_index=True)

    st.subheader("What limits the conclusion?")
    for note in report.get("limitations") or []:
        st.markdown(f"- {note}")

    st.subheader("Evidence gap")
    gap = next(
        (row for row in (report.get("completeness") or []) if row.get("code") == "extension_scores_unlinked"),
        None,
    )
    if gap:
        st.warning(
            "Per-image scores from an agent-written evaluator were not linked to DreamReader "
            "run records. Toolkit status stays **inconclusive** even when the stored evaluation "
            "or an external JSON file reports a count."
        )
        st.json({"code": gap.get("code"), "kind": gap.get("kind"), "suggested_action": gap.get("suggested_action")})
    errors = report.get("errors") or []
    if errors:
        st.subheader("What went wrong?")
        for err in errors:
            st.markdown(f"**{err.get('step')}.** {err.get('consequence')}")

elif view == "HTML report":
    html_path = root / agent["report_html"]
    if html_path.exists():
        html = inline_local_images(html_path.read_text(encoding="utf-8"), html_path.parent)
        components.html(html, height=1100, scrolling=True)
    else:
        st.warning("report.html is missing from the bundle.")

elif view == "Interaction log":
    log_path = root / agent["log"]
    events = [json.loads(line) for line in log_path.read_text().splitlines() if line.strip()]
    st.caption(f"{len(events)} events. Service records only — no GPU, no LLM reconstruction.")
    kinds = sorted({e.get("event_type") for e in events})
    pick = st.multiselect("Event types", kinds, default=["evaluation_recorded", "run_failed", "interpretation_recorded"])
    shown = [e for e in events if e.get("event_type") in set(pick)] if pick else events
    for event in shown:
        refs = (event.get("payload") or {}).get("refs") or {}
        st.markdown(
            f"`seq {event.get('sequence')}` **{event.get('event_type')}** "
            f"{refs.get('run_id') or refs.get('evaluation_id') or refs.get('hypothesis_id') or ''}"
        )
        with st.expander(f"payload {event.get('event_id')}"):
            st.json(event.get("payload") or {})

else:
    excerpt = root / agent["excerpt_html"]
    if excerpt.exists():
        components.html(excerpt.read_text(encoding="utf-8"), height=700, scrolling=True)
    else:
        st.warning("Paper excerpt HTML is missing from the bundle.")

footer()
