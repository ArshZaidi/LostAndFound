from __future__ import annotations

from datetime import datetime, timezone

from nicegui import ui

from components.layout import page, container
from components.icons import svg
from components.seed_loader import boot
from components.ui import toast_ok, toast_err
from services import storage


@ui.page("/item/{item_id}")
async def item_detail(item_id: str):
    await boot()
    listings = await storage.get_listings()
    item = next((l for l in listings if l["id"] == item_id), None)

    with page("browse"):
        if not item:
            ui.html("""
            <section class="section">
              <div class="container" style="text-align:center;">
                <div class="eyebrow is-center">Item not found</div>
                <h1 class="display-3" style="margin:20px 0;">That listing is no longer here.</h1>
                <p style="color:var(--muted);max-width:480px;margin:0 auto 24px;">
                  It may have been resolved, or the link may be stale.
                </p>
                <a href="/listings" class="btn btn-primary">Back to listings</a>
              </div>
            </section>
            """)
            return

        kind = item.get("kind", "found")
        cat = item.get("category", "other")
        tags_html = "".join(
            f'<span class="tag" style="font-size:11px;padding:5px 10px;background:rgba(7,91,69,0.08);border-radius:5px;color:var(--muted);">#{t}</span>'
            for t in item.get("tags", [])
        )
        bounty_html = (
            f'<span class="bounty-badge">₹{item["bounty"]} bounty</span>'
            if item.get("bounty") else ""
        )
        urgency = item.get("urgency", "low")

        saved = await storage.get_saved()
        is_saved = item["id"] in saved

        ui.html(f"""
        <section class="item-hero">
          <div class="container">
            <a href="/listings" class="back-link">← Back to listings</a>
            <div class="item-hero-grid">
              <div>
                <div class="item-detail-media cat-{cat}">
                  <div class="kind-badge {'is-lost' if kind == 'lost' else ''}">{kind}</div>
                  {bounty_html}
                  <div class="glyph">◐</div>
                </div>
                <div style="margin-top:24px;">
                  <div class="eyebrow">Description</div>
                  <p style="font-size:16px;line-height:1.75;color:var(--ink-2);margin-top:12px;">
                    {item.get('description', '')}
                  </p>
                </div>
                <div style="margin-top:28px;">
                  <div class="eyebrow" style="margin-bottom:12px;">Tags</div>
                  <div style="display:flex;gap:8px;flex-wrap:wrap;">{tags_html}</div>
                </div>
              </div>
              <div>
                <div class="detail-panel">
                  <div class="eyebrow" style="margin-bottom:16px;">{kind} · {cat.replace('-', ' ')}</div>
                  <h1 class="display-3" style="margin-bottom:14px;font-size:38px;">{item.get('title','')}</h1>
                  <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:20px;">
                    <span class="urgency urgency-{urgency}"><span class="dot"></span>{urgency.title()} urgency</span>
                    <span class="badge badge-{'lost' if kind=='lost' else 'found'}">{kind}</span>
                  </div>
                  <div style="height:1px;background:var(--line);margin:20px 0;"></div>
                  <div class="detail-row">
                    <div class="detail-row-icon">{svg('map-pin', 16)}</div>
                    <div class="detail-row-body">
                      <div class="label">Location</div>
                      <div class="value">{item.get('location','—')}</div>
                    </div>
                  </div>
                  <div class="detail-row">
                    <div class="detail-row-icon">{svg('clock', 16)}</div>
                    <div class="detail-row-body">
                      <div class="label">Reported</div>
                      <div class="value">{_human(item.get('created_at',''))}</div>
                    </div>
                  </div>
                  <div class="detail-row">
                    <div class="detail-row-icon">{svg('user', 16)}</div>
                    <div class="detail-row-body">
                      <div class="label">Reporter tag (private)</div>
                      <div class="value">#{item.get('owner_tag','—')}</div>
                    </div>
                  </div>
                </div>

                <div style="display:grid;gap:10px;margin-top:24px;">
                  <a href="/chat/{item['id']}" class="btn btn-primary btn-lg btn-block">
                    {svg('chat', 16)} Message #{item.get('owner_tag','—')}
                  </a>
                  <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
                    <button id="save-btn" class="btn btn-ghost btn-block" type="button">
                      {'Saved ✓' if is_saved else 'Save'}
                    </button>
                    <a href="/map" class="btn btn-ghost btn-block">View on map</a>
                  </div>
                </div>

                <div style="margin-top:24px;padding:20px;background:var(--ivory);border:1px solid var(--line);border-radius:12px;">
                  <div class="eyebrow" style="margin-bottom:10px;">How to claim</div>
                  <ol style="padding-left:20px;font-size:13px;color:var(--ink-2);line-height:1.7;">
                    <li>Send a private message with one detail only the owner would know.</li>
                    <li>Coordinate a handover through chat — never share contact details.</li>
                    <li>If unclaimed after 7 days, the finder routes the item to the Lost &amp; Found Centre.</li>
                  </ol>
                  <a href="/fallback" class="chip" style="margin-top:12px;">Physical fallback →</a>
                </div>
              </div>
            </div>
          </div>
        </section>
        """)

        # save handler via JS click
        async def toggle_save():
            saved_list = await storage.get_saved()
            if item["id"] in saved_list:
                saved_list.remove(item["id"])
                await storage.save_saved(saved_list)
                ui.run_javascript("document.getElementById('save-btn').textContent = 'Save';")
            else:
                saved_list.append(item["id"])
                await storage.save_saved(saved_list)
                ui.run_javascript("document.getElementById('save-btn').textContent = 'Saved ✓';")
            toast_ok("Saved." if item["id"] in saved_list else "Removed from saved.")

        ui.on("toggle-save", lambda e: toggle_save())
        ui.run_javascript(
            "document.getElementById('save-btn')?.addEventListener('click', () => emitEvent('toggle-save', {}));"
        )


def _human(iso: str) -> str:
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.strftime("%b %d, %Y · %H:%M")
    except Exception:
        return "—"