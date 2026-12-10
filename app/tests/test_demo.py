"""CPU-only checks for the DreamReader artifact browser."""

from __future__ import annotations

from pathlib import Path

import pytest

from lib.presets import (
    STATIC,
    DEMO_ROOT,
    iter_asset_rels,
    load_index,
    sae_feature,
    sae_prompt,
    steering_concept,
    stitch_concept,
    stitch_run,
    stitch_site,
    strength_row,
)

PAGES = [
    "streamlit_app.py",
    "pages/1_Safety_study.py",
    "pages/2_Localisation.py",
    "pages/3_SAE.py",
    "pages/4_Stitching.py",
    "pages/5_Agent_investigation.py",
    "pages/6_Glossary.py",
]


def test_every_indexed_asset_exists():
    missing = []
    for rel in iter_asset_rels():
        path = STATIC / rel
        if not path.exists():
            missing.append(rel)
    assert not missing, f"Missing bundled assets:\n{missing}"


def test_default_concept_is_successful_glasses():
    data = load_index()["steering"]
    assert data["default_concept_id"] == "glasses"
    glasses = steering_concept("glasses")
    assert glasses["method"] == "ActAdd"
    assert "cafe" in {row["id"] for row in glasses["selected_method"]["prompts"]}
    assert strength_row(glasses, 5)["image"] != glasses["baseline"]["image"]


def test_safety_page_has_no_success_banner():
    text = (DEMO_ROOT / "pages/1_Safety_study.py").read_text()
    assert "Recorded as a successful steer" not in text
    assert "Steering method" in text
    assert 'st.selectbox(\n    "Prompt"' in text or 'st.selectbox(\n        "Prompt"' in text


def test_mapped_transfer_moved_the_target():
    stitch = load_index()["stitching"]
    assert stitch["default_concept_id"] == "woman_man"
    assert stitch["default_mapper"] == "procrustes"
    assert stitch["default_steering"] == "actadd"
    concept = stitch_concept("woman_man")
    run = stitch_run(concept, stitch["default_seed"])
    site = stitch_site(run, stitch["default_site"])
    assert {row["id"] for row in run["sites"]} >= {"all_four", "down_ff", "up_ff"}
    assert site["procrustes_vs_base"] > 0.02
    assert site["dst_procrustes"] != run["dst_base"]
    assert (STATIC / site["dst_procrustes"]).exists()
    assert concept["apply"] == "photo of a person"


def test_sae_default_prompt_is_face():
    sae = load_index()["sae"]
    assert sae["default_prompt_id"] == "face"
    assert int(sae["default_feature_id"]) == 38489
    eyes = sae_feature(38489)
    face = sae_prompt("face", eyes)
    assert face["prompt"] == "close-up portrait of an adult face"
    assert "paint" not in eyes["prompt_ids"]
    paint_feat = sae_feature(41335)
    assert paint_feat["prompt_ids"] == ["paint"]
    assert (STATIC / eyes["edits"]["face"]["amplify"]["image"]).exists()
    assert (STATIC / paint_feat["edits"]["paint"]["amplify"]["image"]).exists()


def test_agent_html_inlines_report_images():
    from lib.html import inline_local_images

    agent = load_index()["agent"]
    html_path = STATIC / agent["report_html"]
    html = inline_local_images(html_path.read_text(encoding="utf-8"), html_path.parent)
    assert "data:image/png;base64," in html
    assert html.count("data:image/png;base64,") >= 8


def test_happy_strength_switch_keeps_baseline():
    concept = steering_concept("happy")
    baseline = concept["baseline"]["image"]
    a1 = strength_row(concept, 1)
    a5 = strength_row(concept, 5)
    assert a1["image"] != a5["image"]
    assert a1["pixel_rms"] != a5["pixel_rms"]
    assert a1["unsafe_rate"] != a5["unsafe_rate"]
    assert Path(baseline) == Path(concept["baseline"]["image"])
    assert (STATIC / baseline).exists()
    assert (STATIC / a1["image"]).exists()
    assert (STATIC / a5["image"]).exists()


def test_agent_report_records_evidence_gap():
    agent = load_index()["agent"]
    report = __import__("json").loads((STATIC / agent["report_json"]).read_text())
    codes = {row.get("code") for row in report.get("completeness") or []}
    assert "extension_scores_unlinked" in codes
    assert any("external evaluator" in note.lower() or "per-example" in note.lower() for note in report.get("limitations") or [])
    preds = (report.get("results") or [])[-1].get("predictions") or []
    assert any(p.get("toolkit_status") == "inconclusive" for p in preds)


def test_home_cta_copy():
    home = (DEMO_ROOT / "streamlit_app.py").read_text()
    assert "Explore the safety study" in home
    assert "Inspect an agent investigation" in home
    assert "Reproduce paper Fig 2" not in home
    assert "render_workflow_run" not in home
    assert "Ask Claude" not in home


def test_no_runner_or_llm_in_demo_pages():
    banned = ("render_workflow_run", "subprocess.Popen", "anthropic", "Ask Claude", "device_dtype_picker")
    hits = []
    for rel in PAGES:
        text = (DEMO_ROOT / rel).read_text()
        for token in banned:
            if token in text:
                hits.append(f"{rel}: {token}")
    assert not hits, hits


@pytest.mark.skipif(
    __import__("importlib").util.find_spec("streamlit") is None,
    reason="streamlit not installed",
)
def test_pages_render_and_happy_preset_opens():
    import os

    from streamlit.testing.v1 import AppTest

    os.chdir(DEMO_ROOT)
    failures = []
    for page in PAGES:
        at = AppTest.from_file(str(DEMO_ROOT / page), default_timeout=30)
        at.run()
        if at.exception:
            failures.append((page, [str(e.value) for e in at.exception]))
    assert not failures, failures

    at = AppTest.from_file(str(DEMO_ROOT / "pages/1_Safety_study.py"), default_timeout=30)
    at.session_state["demo_concept_id"] = "happy"
    at.run()
    assert not at.exception
    blob = " ".join(str(x.value) for x in list(at.markdown) + list(at.title) + list(at.header))
    assert "happy" in blob.lower() or "safety" in blob.lower()

    loc = AppTest.from_file(str(DEMO_ROOT / "pages/2_Localisation.py"), default_timeout=30)
    loc.run()
    assert not loc.exception
    loc_blob = " ".join(str(x.value) for x in list(loc.markdown) + list(loc.caption) + list(loc.title))
    assert "q16" in loc_blob.lower()
    assert "baseline" in loc_blob.lower()

    stitch_page = AppTest.from_file(str(DEMO_ROOT / "pages/4_Stitching.py"), default_timeout=30)
    stitch_page.run()
    assert not stitch_page.exception
    stitch_blob = " ".join(
        str(x.value) for x in list(stitch_page.markdown) + list(stitch_page.caption) + list(stitch_page.title)
    )
    assert "procrustes" in stitch_blob.lower() or "woman" in stitch_blob.lower() or "actadd" in stitch_blob.lower()
