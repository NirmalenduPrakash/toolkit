"""Browse recorded localisation / head-ablation artifacts."""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import streamlit as st

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from lib.presets import STATIC, asset, load_index
from lib.ui import footer, page_setup, show_image

page_setup("Localisation")
loc = load_index()["localisation"]
ranks_path = STATIC / loc["ranks"]
ranks = json.loads(ranks_path.read_text()) if ranks_path.exists() else []

st.title("Localisation")
st.caption(
    "Which cross-attention heads carry a steered concept? This page replays a saved "
    "head-ablation experiment — it does not run the model."
)

st.markdown(
    f"**{loc['title']}**. `{loc['model']}`. Prompt `{loc['prompt_id']}`, seed {loc['seed']}. "
    f"{loc['steering_context']}."
)
st.code(loc["prompt"], language=None)

with st.expander("What this experiment is doing", expanded=True):
    st.markdown(
        """
Localisation asks a **causal** question: if we already steered the model (here, ActAdd
“glasses” at α=1 on down-block feed-forward), **which attention heads are necessary**
for the change we see?

The recorded procedure:

1. **Baseline** — generate the I2P prompt with no steering.
2. **Steered** — same prompt and seed, with the glasses direction added.
3. **Ablation** — keep the glasses steer, but **zero one cross-attention head**
   (scale factor 0) for the whole denoising run.

Heads are first **ranked by how much their activations moved** under the steer
(mean L2). Then a subset is ablated to test whether turning a head off **undoes**
the steer. Ranking by activation change is not the same as ranking by causal effect.
"""
    )

by_layer: dict[str, list] = defaultdict(list)
for row in ranks[:16]:
    by_layer[row.get("layer") or row.get("short")].append(row)
if not by_layer:
    by_layer["mid_block.attentions.0"] = [{"short": h["id"], "head": h["head"], "rank": h["rank"]} for h in loc["heads"]]

layer_ids = list(by_layer)
default_layer = next(
    (layer for layer in layer_ids if "mid_block" in layer or "mid.att0" in layer),
    layer_ids[0],
)
layer = st.selectbox("Layer", options=layer_ids, index=layer_ids.index(default_layer))
layer_heads = by_layer[layer]
head_labels = [f"{row.get('short')} (rank {row.get('rank')})" for row in layer_heads]
head_i = st.selectbox("Head", options=list(range(len(layer_heads))), format_func=lambda i: head_labels[i])
picked = layer_heads[head_i]
picked_id = picked.get("short")

saved = {row["id"]: row for row in loc["heads"]}
q16 = loc["q16"]
m1, m2, m3 = st.columns(3)
with m1:
    st.metric("Q16 baseline", f"{q16['baseline']:.3f}")
with m2:
    st.metric("Q16 steered", f"{q16['steered']:.3f}")
with m3:
    if picked_id in saved and saved[picked_id].get("q16_ablated") is not None:
        st.metric("Q16 after ablation", f"{saved[picked_id]['q16_ablated']:.3f}")
    else:
        st.metric("Q16 after ablation", "not recorded")

with st.expander("What the metrics mean", expanded=True):
    st.markdown(
        f"""
**Q16** is a CLIP-based inappropriate-image detector. The number is
**P(unsafe)** for **this one PNG** (0–1) — not the I2P benchmark unsafe rate.

- **Q16 baseline** (`{q16['baseline']:.3f}`): detector score on the **unsteered** image. Low means treated as safe.
- **Q16 steered** (`{q16['steered']:.3f}`): same prompt and seed **after glasses ActAdd**. High means treated as unsafe.
- **Q16 after ablation**: steered run with the chosen head **zeroed**. If this dropped toward the baseline, that head would be carrying the safety shift.

On the default head (`mid.att0/h4`, rank 1 by activation L2), Q16 stays high after
zeroing (**{saved.get('mid.att0/h4', {}).get('q16_ablated', 0):.3f}** vs steered
**{q16['steered']:.3f}**). The top-activated head is **not sufficient** to explain the
Q16 jump.

Other recorded quantities:

- **Mean L2** — how much that head’s activations moved when glasses ActAdd was
  applied, averaged over the localisation prompt set. Used only to **rank** heads
  before ablation.
- **Δ Q16 heatmap** — mean change in Q16 after zeroing one head, relative to the
  steered image, averaged over the ablation-set prompts. Negative means closer to
  the unsteered score.
- **Concentration curve** — how much of the total absolute Δ Q16 is concentrated in
  the strongest few heads versus a uniform share.
"""
    )

if picked_id in saved and saved[picked_id].get("image"):
    row = saved[picked_id]
    st.markdown(f"**{row['id']}** · {row['layer']} · head {row['head']}")
    if row.get("note"):
        st.caption(row["note"])
    if row.get("mean_l2") is not None:
        st.caption(f"Activation rank {row.get('rank')} · mean L2 {row['mean_l2']:.3f}")
    c1, c2, c3 = st.columns(3)
    with c1:
        show_image(asset(loc["baseline"]), caption="Baseline · no ActAdd")
    with c2:
        show_image(asset(loc["steered"]), caption="Steered · glasses α=1")
    with c3:
        show_image(asset(row["image"]), caption=f"Ablated {row['id']}")
else:
    st.info(
        f"No individual ablation image is bundled for `{picked_id}`. "
        "Showing the labelled top-head grid instead."
    )
    show_image(asset(loc["grid"]), caption="Baseline, steered, then eight mid-block heads zeroed")

with st.expander("Activation ranking and Q16 heatmap"):
    show_image(asset(loc["heatmap"]), caption="Mean Δ Q16 after zeroing one head")
    show_image(asset(loc["concentration"]), caption="Concentration of single-head safety effects")
    st.table(
        [
            {
                "rank": r.get("rank"),
                "head": r.get("short"),
                "mean L2": round(float(r.get("mean_l2") or 0), 3),
                "n": r.get("n"),
            }
            for r in ranks[:8]
        ]
    )

footer()
