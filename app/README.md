# DreamReader preset demo

CPU-only Streamlit browser for **saved** steering, localisation, SAE, stitching,
and agent-report artifacts. It does not train, generate images, or call an LLM.

Entry point for Streamlit Community Cloud: `app/streamlit_app.py`.

```bash
python -m pip install -r app/requirements.txt
python -m streamlit run app/streamlit_app.py
```

Every sidebar page under `app/pages/` loads bundled files from `app/static/`.
Local experiment CLI (`make steer`, `make stitch`, …) is unchanged on this branch.
