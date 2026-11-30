from __future__ import annotations

from datetime import datetime, timezone

from nicegui import ui

from components.layout import page, container
from components.icons import svg
from components.seed_loader import boot
from services import api, storage
from services.api import APIError


@ui.page("/verify")
async def verify():
    await boot()
    current = await storage.get_verification()
    status = current.get("status", "unverified")
    verified_at = current.get("verified_at")

    with page("browse"):
        ui.html("""
        <section class="section-sm">
          <div class="container">
            <a href="/" class="back-link">← Back</a>
            <div class="eyebrow">ID verification</div>
            <h1 class="display-3" style="margin:16px 0 12px;">Verify without exposing.</h1>
            <p style="color:var(--muted);font-size:16px;max-width:620px;">
              Upload your campus ID. Our OCR backend reads the fields and returns
              a yes/no result — we only persist the verification <em>status</em>.
              The image is never stored in LocalStorage, and the raw ID is never shown.
            </p>
          </div>
        </section>
        """)

        with container():
            status_cls = "is-verified" if status == "verified" else ""
            icon = svg("check", 22) if status == "verified" else svg("shield", 22)
            status_text = "Verified student" if status == "verified" else "Not yet verified"
            sub = (
                f"Verified on {verified_at}" if status == "verified"
                else "Upload a photo of your student ID to become a verified member."
            )
            ui.html(f"""
            <div class="verify-status {status_cls}">
              <div class="verify-status-icon">{icon}</div>
              <div>
                <div style="font-size:16px;font-weight:700;color:var(--ink);">{status_text}</div>
                <div style="font-size:13px;color:var(--muted);margin-top:2px;">{sub}</div>
              </div>
            </div>
            """)

            with ui.element("div").classes("form-shell"):
                ui.html(f"""
                <div class="form-field">
                  <label>Campus student ID</label>
                  <div class="upload-zone" id="id-zone">
                    <div class="upload-icon">{svg('upload', 20)}</div>
                    <p>Click to upload your ID</p>
                    <small>JPEG / PNG · 5MB max · processed once, not stored</small>
                    <input type="file" accept="image/*" id="id-file" style="display:none;" />
                    <div id="id-preview" style="display:none;margin-top:16px;"></div>
                  </div>
                </div>
                <div style="display:flex;gap:10px;">
                  <button class="btn btn-primary" id="verify-btn" type="button">Verify ID</button>
                  <a href="/fallback" class="btn btn-ghost">Prefer in-person?</a>
                </div>
                <div id="verify-result"></div>
                """)

    async def run_verify():
        img = await ui.run_javascript("window.__idImage || null", timeout=3.0)
        if not img:
            ui.notify("Please upload an ID image first.", type="warning")
            return
        ui.run_javascript("document.getElementById('verify-result').innerHTML = '<div class=\"loading-block\"><span class=\"spinner\"></span><span>Reading ID…</span></div>';")
        try:
            resp = await api.ocr_verify(img, "student_id")
            verified = bool((resp or {}).get("verified"))
            conf = float((resp or {}).get("confidence", 0.0))
            fields = (resp or {}).get("fields") or {}
            # Persist status only (never fields or images)
            await storage.save_verification({
                "status": "verified" if verified else "rejected",
                "verified_at": datetime.now(timezone.utc).strftime("%b %d, %Y"),
            })
            # Add verified badge to profile
            if verified:
                prof = await storage.get_profile()
                badges = prof.get("badges", [])
                if "verified" not in badges:
                    badges.append("verified")
                prof["badges"] = badges
                prof["xp"] = prof.get("xp", 0) + 30
                await storage.save_profile(prof)
            colour = "var(--emerald)" if verified else "var(--vermilion-deep)"
            status_line = "Verified ✓" if verified else "Could not verify"
            ui.run_javascript(f"""
              (() => {{
                const el = document.getElementById('verify-result');
                if (!el) return;
                el.innerHTML = `
                  <div style="margin-top:24px;padding:24px;border:1px solid {colour};border-radius:12px;">
                    <div style="font-size:20px;font-weight:800;color:{colour};margin-bottom:6px;">{status_line}</div>
                    <div style="font-size:13px;color:var(--muted);">Confidence: {int(conf*100)}%</div>
                    <div style="font-size:13px;color:var(--ink-2);margin-top:10px;">Only the status is stored locally — fields were not saved and the image was discarded.</div>
                  </div>
                `;
              }})();
            """)
            # Clear in-memory image immediately after use
            ui.run_javascript("window.__idImage = null; document.getElementById('id-preview').innerHTML = ''; document.getElementById('id-preview').style.display='none';")
        except APIError as e:
            ui.run_javascript(f"""
              (() => {{
                const el = document.getElementById('verify-result');
                if (!el) return;
                el.innerHTML = `<div style="margin-top:24px;padding:20px;border:1px solid var(--vermilion);border-radius:12px;background:var(--vermilion-soft);font-size:14px;color:var(--vermilion-deep);">Backend unavailable: {e}. Try again later or visit the Lost &amp; Found Centre in person.</div>`;
              }})();
            """)

    ui.on("verify-run", lambda e: run_verify())
    ui.run_javascript("""
    (() => {
      const zone = document.getElementById('id-zone');
      const input = document.getElementById('id-file');
      const preview = document.getElementById('id-preview');
      if (!zone) return;
      zone.addEventListener('click', (e) => { if (e.target.tagName !== 'INPUT') input.click(); });
      input.addEventListener('change', () => {
        const f = input.files[0];
        if (!f) return;
        const reader = new FileReader();
        reader.onload = () => {
          window.__idImage = reader.result;
          preview.style.display = 'block';
          preview.innerHTML = `<img src="${reader.result}" style="max-width:100%;border-radius:10px;max-height:200px;object-fit:cover;" />`;
        };
        reader.readAsDataURL(f);
      });
      document.getElementById('verify-btn')?.addEventListener('click', () => emitEvent('verify-run', {}));
    })();
    """)