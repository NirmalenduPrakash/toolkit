"""Shared Streamlit chrome for the DreamReader artifact browser."""

from __future__ import annotations

from pathlib import Path

import streamlit as st


def page_setup(title: str) -> None:
    st.set_page_config(page_title=f"{title} · DreamReader demo", layout="wide")


def footer() -> None:
    st.sidebar.divider()
    st.sidebar.caption(
        "This demo only loads saved artifacts. It does not train, generate images, or call an LLM."
    )
    if st.sidebar.button("Clear cache", use_container_width=True, key="__demo_clear_cache"):
        st.cache_data.clear()
        st.cache_resource.clear()
        st.sidebar.success("Cleared.")


def show_image(path: Path | None, *, caption: str | None = None) -> None:
    if path is None or not path.exists():
        st.warning(f"Missing artifact{': ' + caption if caption else '.'}")
        return
    st.image(str(path), caption=caption, width="stretch")


def metric_or_missing(label: str, value, *, fmt: str | None = None) -> None:
    if value is None:
        st.metric(label, "not recorded")
        return
    if fmt:
        st.metric(label, fmt.format(value))
    else:
        st.metric(label, value)
