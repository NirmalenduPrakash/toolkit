"""Make exported HTML reports displayable inside Streamlit (srcdoc iframes)."""

from __future__ import annotations

import base64
import mimetypes
import re
from pathlib import Path


def inline_local_images(html: str, base_dir: Path) -> str:
    """Replace relative img src with data URIs so components.html can show them."""

    def repl(match: re.Match) -> str:
        prefix, src, suffix = match.group(1), match.group(2), match.group(3)
        if src.startswith(("data:", "http://", "https://", "//")):
            return match.group(0)
        path = (base_dir / src).resolve()
        if not path.exists() or not path.is_file():
            return match.group(0)
        mime = mimetypes.guess_type(path.name)[0] or "image/png"
        payload = base64.b64encode(path.read_bytes()).decode("ascii")
        return f'{prefix}data:{mime};base64,{payload}{suffix}'

    return re.sub(r'(src=["\'])([^"\']+)(["\'])', repl, html)
