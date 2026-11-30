from __future__ import annotations

from nicegui import ui

from components.layout import page, container
from components.icons import svg
from components.seed_loader import boot
from components.ui import toast_ok
from services import storage
from services.seed import DEMO_USER


BADGES = [
    {"id": "first_report", "name": "First Report", "desc": "Reported your first item", "icon": "flag"},
    {"id": "finder", "name": "Finder", "desc": "Reported a found item", "icon": "compass"},
    {"id": "guardian", "name": "Guardian", "desc": "Returned an item to its owner", "icon": "shield"},
    {"id": "detective", "name": "Detective", "desc": "Made 5 successful matches", "icon": "search"},
    {"id": "helper", "name": "Good Samaritan", "desc": "Helped 10 people via chat", "icon": "heart"},
    {"id": "verified", "name": "Verified Student", "desc": "Completed ID verification", "icon": "check"},
    {"id": "veteran", "name": "Campus Veteran", "desc": "Reached level 5", "icon": "star"},
    {"id": "curator", "name": "Curator", "desc": "Curated 3 accurate descriptions", "icon": "book"},
]

LEVELS = [0, 100, 250, 500, 800, 1200, 1800, 2500, 3500, 5000]


def _level_for(xp: int) -> tuple[int, int, int]:
    """Return (level, xp_into_level, xp_span_of_level)."""
    for i in range(len(LEVELS) - 1, -1, -1):
        if xp >= LEVELS[i]:
            span = (LEVELS[i + 1] - LEVELS[i]) if i + 1 < len(LEVELS) else 1
            return i + 1, xp - LEVELS[i], span
    return 1, xp, LEVELS[1]


@ui.page("/profile")
async def profile_page():
    await boot()
    prof = await storage.get_profile() or dict(DEMO_USER)
    xp = int(prof.get("xp", 0))
    level, into, span = _level_for(xp)
    pct = int(min(100, (into / span) * 100)) if span else 0
    owned = [b for b in BADGES if b["id"] in prof.get("badges", [])]
    locked = [b for b in BADGES if b["id"] not in prof.get("badges", [])]
    listings = await storage.get_listings()
    my_listings = [l for l in listings if l.get("owner_id") == "you"]

    with page("profile"):
        ui.html(f"""
        <section class="profile-hero">
          <div class="container profile-hero-inner">
            <div class="profile-avatar">{prof.get('initials','AK')}</div>
            <div>
              <div class="profile-tag">IDENTITY TAG · #{prof.get('tag','BLUE-FOX-42')}</div>
              <h1>{prof.get('name','Arsh Kapoor')}</h1>
              <div class="profile-dept">{prof.get('department','')}</div>
              <div class="xp-bar-wrap">
                <div class="xp-bar-meta">
                  <span>LEVEL {level} · {xp} XP</span>
                  <span>{into} / {span} to next</span>
                </div>
                <div class="xp-bar"><div class="xp-bar-fill" style="width:{pct}%"></div></div>
              </div>
            </div>
            <div class="profile-hero-stats">
              <div>
                <div class="stat-value" data-count="{xp}">0</div>
                <div class="stat-label">Total XP</div>
              </div>
              <div>
                <div class="stat-value" data-count="{len(owned)}">0</div>
                <div class="stat-label">Badges</div>
              </div>
              <div>
                <div class="stat-value" data-count="{len(my_listings)}">0</div>
                <div class="stat-label">Reports</div>
              </div>
            </div>
          </div>
        </section>
        """)

        with container():
            ui.html('<section class="section-sm">')
            # Badges
            ui.html('<div class="eyebrow" style="margin-bottom:20px;">Badges earned</div>')
            if owned:
                with ui.element("div").classes("badge-grid").style("margin-bottom:32px;"):
                    for b in owned:
                        ui.html(f"""
                        <div class="badge-card reveal">
                          <div class="badge-icon">{svg(b['icon'], 24)}</div>
                          <h4>{b['name']}</h4>
                          <p>{b['desc']}</p>
                        </div>
                        """)
            else:
                ui.html('<p class="muted" style="margin-bottom:24px;">No badges yet — start by reporting an item.</p>')

            if locked:
                ui.html('<div class="eyebrow" style="margin-bottom:20px;">Next up</div>')
                with ui.element("div").classes("badge-grid"):
                    for b in locked[:4]:
                        ui.html(f"""
                        <div class="badge-card is-locked">
                          <div class="badge-icon">{svg(b['icon'], 24)}</div>
                          <h4>{b['name']}</h4>
                          <p>{b['desc']}</p>
                        </div>
                        """)
            ui.html("</section>")

            # Reports
            ui.html('<section class="section-sm">')
            ui.html('<div class="section-head"><div class="section-head-text"><div class="eyebrow">Your reports</div><h2 class="display-3">Recent activity.</h2></div></div>')
            if my_listings:
                with ui.element("div").classes("item-grid"):
                    from components.item_card import render_card
                    for l in my_listings[:3]:
                        render_card(l)
            else:
                ui.html("""
                <div class="empty-state">
                  <div class="empty-mark">◎</div>
                  <h3>No reports yet</h3>
                  <p>Report a lost or found item to start building your profile.</p>
                  <a href="/report/lost" class="btn btn-primary">Report your first item</a>
                </div>
                """)
            ui.html("</section>")

            # Settings / reset
            ui.html(f"""
            <section class="section-sm" id="reset">
              <div class="sidebar-card">
                <h4>Demo settings</h4>
                <p style="font-size:13px;color:var(--muted);margin-bottom:16px;">
                  All demo data (listings, chat history, XP, badges, verification
                  status) lives only in this browser's LocalStorage. Resetting
                  clears the namespace <code>foundry.v1.*</code> and re-seeds
                  the sample data on next reload.
                </p>
                <button class="btn btn-accent" id="reset-demo-btn">Reset demo data</button>
              </div>
            </section>
            """)

        async def do_reset():
            await storage.reset_demo()
            toast_ok("Demo reset. Reloading…")
            ui.run_javascript("setTimeout(() => location.reload(), 600);")

        ui.on("reset-demo", lambda e: do_reset())
        ui.run_javascript(
            "document.getElementById('reset-demo-btn')?.addEventListener('click', () => emitEvent('reset-demo', {}));"
        )