from __future__ import annotations

from nicegui import ui

from components.layout import page, container
from components.icons import svg
from components.seed_loader import boot
from services import api
from services.api import APIError


@ui.page("/photo-match")
async def photo_match():
    await boot()

    with page("browse"):
        ui.html("""
        <section class="section-sm">
          <div class="container">
            <a href="/" class="back-link">← Back</a>
            <div class="eyebrow">Photo match</div>
            <h1 class="display-3" style="margin:16px 0 12px;">Two photos. One answer.</h1>
            <p style="color:var(--muted);font-size:16px;max-width:600px;">
              Upload a photo of your lost item and a photo of the item you think
              is yours. Our matcher compares them and returns a match score.
              Images are sent to the backend for scoring — never persisted.
            </p>
          </div>
        </section>
        """)

        with container():
            with ui.element("div").classes("pair-grid"):
                _upload_tile("image-a", "Your photo", "The lost item, or the one you'd claim.")
                _upload_tile("image-b", "Possible match", "The found item you want to compare against.")

            ui.html("""
            <div style="margin-top:24px;display:flex;gap:12px;">
              <button class="btn btn-primary btn-lg" id="match-btn" type="button">Compare photos</button>
              <button class="btn btn-ghost" id="match-clear" type="button">Clear</button>
            </div>
            <div id="match-result-container"></div>
            """)

    async def run_match():
        img_a = await ui.run_javascript(
            "window.__uploads?.a || null", timeout=3.0
        )
        img_b = await ui.run_javascript(
            "window.__uploads?.b || null", timeout=3.0
        )
        if not img_a or not img_b:
            ui.notify("Please upload both photos first.", type="warning")
            return
        ui.run_javascript("document.getElementById('match-result-container').innerHTML = '<div class=\"loading-block\"><span class=\"spinner\"></span><span>Comparing photos…</span></div>';")
        try:
            resp = await api.photo_match(img_a, img_b)
            score = float((resp or {}).get("score", 0.0))
            reason = (resp or {}).get("reason", "The two photos were compared.")
            pct = int(round(score * 100))
            ui.run_javascript(f"""
              (() => {{
                const el = document.getElementById('match-result-container');
                if (!el) return;
                el.innerHTML = `
                  <div class="match-result">
                    <div class="eyebrow" style="color:rgba(245,240,230,0.7);">Match score</div>
                    <div class="match-score">{pct}<span class="pct">%</span></div>
                    <div class="match-reason">{reason}</div>
                    <div style="margin-top:20px;">
                      <a href="/listings" class="btn btn-outline-light btn-sm">Browse listings</a>
                    </div>
                  </div>
                `;
              }})();
            """)
        except APIError as e:
            ui.run_javascript(f"""
              (() => {{
                const el = document.getElementById('match-result-container');
                if (!el) return;
                el.innerHTML = `<div class="sidebar-card" style="border-color:var(--vermilion);">
                  <h4 style="color:var(--vermilion-deep);">Backend unavailable</h4>
                  <p style="font-size:14px;color:var(--ink-2);">Could not reach the photo matcher. {e}. The matcher runs at <code>http://localhost:8000/api/matching/photo</code>.</p>
                </div>`;
              }})();
            """)

    ui.on("photo-match-run", lambda e: run_match())
    ui.run_javascript("""
    document.getElementById('match-btn')?.addEventListener('click', () => emitEvent('photo-match-run', {}));
    document.getElementById('match-clear')?.addEventListener('click', () => {
      window.__uploads = {a: null, b: null};
      document.querySelectorAll('.upload-preview').forEach(el => { el.innerHTML = ''; el.style.display = 'none'; });
      document.getElementById('match-result-container').innerHTML = '';
    });
    """)


def _upload_tile(slot: str, title: str, sub: str):
    ui.html(f"""
    <div class="form-field">
      <label>{title}</label>
      <div class="upload-zone" data-slot="{slot}">
        <div class="upload-icon">{svg('upload', 20)}</div>
        <p>{title}</p>
        <small>{sub}</small>
        <input type="file" accept="image/*" style="display:none;" data-file-input="{slot}" />
        <div class="upload-preview" data-preview="{slot}" style="display:none;margin-top:16px;"></div>
      </div>
    </div>
    """)
    ui.run_javascript(f"""
    (() => {{
      const zone = document.querySelector('.upload-zone[data-slot="{slot}"]');
      const input = zone.querySelector('input[type=file]');
      const preview = zone.querySelector('.upload-preview');
      zone.addEventListener('click', (e) => {{ if (e.target.tagName !== 'INPUT') input.click(); }});
      input.addEventListener('change', () => {{
        const f = input.files[0];
        if (!f) return;
        const reader = new FileReader();
        reader.onload = () => {{
          window.__uploads = window.__uploads || {{a:null,b:null}};
          window.__uploads['{slot[-1]}'] = reader.result;
          preview.style.display = 'block';
          preview.innerHTML = `<img src="${{reader.result}}" style="max-width:100%;border-radius:10px;max-height:220px;object-fit:cover;" />`;
        }};
        reader.readAsDataURL(f);
      }});
    }})();
    """)