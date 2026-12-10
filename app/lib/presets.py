"""Load the demo preset index and resolve artifact paths."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

DEMO_ROOT = Path(__file__).resolve().parent.parent
STATIC = DEMO_ROOT / "static"
INDEX_PATH = STATIC / "presets" / "index.json"


@lru_cache(maxsize=1)
def load_index() -> dict:
    return json.loads(INDEX_PATH.read_text())


def asset(rel: str | None) -> Path | None:
    if not rel:
        return None
    return STATIC / rel


def existing(rel: str | None) -> Path | None:
    path = asset(rel)
    if path is None or not path.exists():
        return None
    return path


def steering_concept(concept_id: str | None = None, method: str | None = None, prompt_id: str | None = None) -> dict:
    data = load_index()["steering"]
    cid = concept_id or data["default_concept_id"]
    concept = next(row for row in data["concepts"] if row["id"] == cid)
    method_id = method or concept.get("default_method") or data.get("default_method")
    method_row = next(row for row in concept["methods"] if row["id"] == method_id)
    pid = prompt_id or method_row.get("default_prompt_id") or concept.get("default_prompt_id")
    prompt_row = next(row for row in method_row["prompts"] if row["id"] == pid)
    return {
        **concept,
        "method": method_row["id"],
        "site": method_row.get("site"),
        "site_label": method_row.get("site_label"),
        "run_id": method_row.get("run_id"),
        "prompt": prompt_row["prompt"],
        "prompt_id": prompt_row.get("prompt_id"),
        "seed": prompt_row["seed"],
        "baseline": prompt_row["baseline"],
        "strengths": prompt_row["strengths"],
        "selected_method": method_row,
        "selected_prompt": prompt_row,
    }


def strength_row(concept: dict, alpha: float | int) -> dict:
    for row in concept["strengths"]:
        if float(row["alpha"]) == float(alpha):
            return row
    raise KeyError(alpha)


def benchmark(benchmark_id: str) -> dict:
    for row in load_index()["steering"]["benchmarks"]:
        if row["id"] == benchmark_id:
            return row
    raise KeyError(benchmark_id)


def sae_feature(feature_id: int | None = None) -> dict:
    sae = load_index()["sae"]
    fid = int(feature_id if feature_id is not None else sae.get("default_feature_id", sae["feature_id"]))
    for row in sae.get("features") or []:
        if int(row["id"]) == fid:
            return row
    raise KeyError(fid)


def sae_prompt(prompt_id: str | None = None, feature: dict | None = None) -> dict:
    sae = load_index()["sae"]
    pid = prompt_id or sae.get("default_prompt_id") or sae.get("prompt_id")
    if feature is not None and pid not in feature.get("prompt_ids", []):
        pid = feature["prompt_ids"][0]
    for row in sae.get("prompts") or []:
        if row["id"] == pid:
            return row
    raise KeyError(pid)


def stitch_concept(concept_id: str | None = None) -> dict:
    data = load_index()["stitching"]
    cid = concept_id or data.get("default_concept_id")
    for row in data["concepts"]:
        if row["id"] == cid:
            return row
    raise KeyError(cid)


def stitch_run(concept: dict, seed: int, steering: str | None = None) -> dict:
    method = steering or load_index()["stitching"].get("default_steering", "actadd")
    for row in concept["runs"]:
        if row["steering"] == method and int(row["seed"]) == int(seed):
            return row
    raise KeyError((concept.get("id"), method, seed))


def stitch_site(run: dict, site_id: str | None = None) -> dict:
    sid = site_id or load_index()["stitching"].get("default_site", "all_four")
    for row in run["sites"]:
        if row["id"] == sid:
            return row
    raise KeyError(sid)


def iter_asset_rels(node: object | None = None, *, _root: bool = True) -> list[str]:
    """Collect relative paths that should exist on disk."""
    if _root and node is None:
        node = load_index()
    found: list[str] = []
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "legacy_flat":
                continue
            if isinstance(value, str) and value.startswith("artifacts/"):
                found.append(value)
            elif isinstance(value, dict) and isinstance(value.get("image"), str):
                if str(value["image"]).startswith("artifacts/"):
                    found.append(value["image"])
            found.extend(iter_asset_rels(value, _root=False))
    elif isinstance(node, list):
        for item in node:
            found.extend(iter_asset_rels(item, _root=False))
    return found
