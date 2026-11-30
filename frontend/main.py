# frontend/main.py — top of file
from __future__ import annotations

import sys
from pathlib import Path

# Ensure this directory is importable as the package root, regardless of cwd
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from nicegui import app, ui  # noqa: E402

from config import STATIC_DIR, APP_NAME  # noqa: E402

app.add_static_files("/static", str(STATIC_DIR))

ui.add_body_html("""
<script>
  document.documentElement.classList.add('foundry-js');
</script>
<noscript>
  <style>
    .reveal, .reveal-left, .reveal-scale { opacity: 1 !important; transform: none !important; }
  </style>
</noscript>
""")
ui.add_head_html("""
<style>
  /* Visible-by-default guard: hidden only when the reveal script sets it */
  html.foundry-js .reveal:not(.is-visible),
  html.foundry-js .reveal-left:not(.is-visible),
  html.foundry-js .reveal-scale:not(.is-visible) {
    opacity: 0;
    transform: translateY(22px);
  }
</style>
""")


import pages.landing        # noqa: E402,F401
import pages.listings       # noqa: E402,F401
import pages.item_detail    # noqa: E402,F401
import pages.report         # noqa: E402,F401
import pages.map_page       # noqa: E402,F401
import pages.profile        # noqa: E402,F401
import pages.community      # noqa: E402,F401
import pages.chat           # noqa: E402,F401
import pages.assistant      # noqa: E402,F401
import pages.photo_match    # noqa: E402,F401
import pages.verify         # noqa: E402,F401
import pages.fallback       # noqa: E402,F401

# ... rest of file unchanged (the @ui.page("/404") block and ui.run(...))


@ui.page("/404")
async def not_found():
    from components.layout import page
    with page():
        ui.html("""
        <section class="section">
          <div class="container" style="text-align:center;">
            <div class="eyebrow is-center">Page not found</div>
            <h1 class="display-2" style="margin:20px 0;">404.</h1>
            <p style="color:var(--muted);max-width:400px;margin:0 auto 24px;">
              That page is a dead end. Head back to where the items are.
            </p>
            <a href="/" class="btn btn-primary">Back to home</a>
          </div>
        </section>
        """)


if __name__ in {"__main__", "__mp_main__"}:
    ui.run(
        title=f"{APP_NAME} — Campus Lost & Found",
        host="0.0.0.0",
        port=8080,
        show=False,
        favicon="🔍",
    )