"""Fold tutorial.css and img/*.png into one self-contained HTML file.

The result has no external references at all, so it opens offline and survives
being moved anywhere -- including a host that blocks every outbound request.

    .venv/bin/python Tutorial/build_standalone.py
"""

from __future__ import annotations

import base64
import mimetypes
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "index.html")
CSS = os.path.join(HERE, "tutorial.css")
OUT = os.path.join(HERE, "EP04-standalone.html")


def main() -> None:
    html = open(SRC, encoding="utf-8").read()

    css = open(CSS, encoding="utf-8").read()
    html = html.replace(
        '<link rel="stylesheet" href="tutorial.css">',
        f"<style>\n{css}\n</style>",
    )

    inlined = 0

    def embed(m: re.Match) -> str:
        nonlocal inlined
        rel = m.group(1)
        path = os.path.join(HERE, rel)
        if not os.path.exists(path):
            raise SystemExit(f"missing image: {rel}")
        mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
        b64 = base64.b64encode(open(path, "rb").read()).decode("ascii")
        inlined += 1
        return f'src="data:{mime};base64,{b64}"'

    html = re.sub(r'src="(img/[^"]+)"', embed, html)

    leftover = re.findall(r'(?:src|href)="(?!data:|#)([^"]+)"', html)
    if leftover:
        raise SystemExit(f"still referencing external files: {leftover}")

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"{os.path.basename(OUT)}  {os.path.getsize(OUT)/1e6:.2f} MB  "
          f"({inlined} images inlined, 0 external references)")


if __name__ == "__main__":
    main()
