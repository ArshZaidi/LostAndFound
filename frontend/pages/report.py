from __future__ import annotations

import uuid
from datetime import datetime, timezone

from nicegui import ui

from components.layout import page, container
from components.icons import svg
from components.seed_loader import boot
from components.ui import toast_ok, toast_err
from services import storage
from services.seed import LOCATIONS, CATEGORIES


def _report_form(kind: str):
    title = "Report a lost item" if kind == "lost" else "Report a found item"
    sub = (
        "Describe what you lost, where, and when. Add at least one distinguishing detail."
        if kind == "lost" else
        "Describe what you found and where. Keep it accurate — finders use this to match."
    )
    accent = "lost" if kind == "lost" else "found"

    ui.html(f"""
    <section class="section-sm">
      <div class="container">
        <a href="/" class="back-link">← Back</a>
        <div class="eyebrow">{title}</div>
        <h1 class="display-3" style="margin:16px 0 12px;">
          {'Losing something is stressful.' if kind == 'lost' else 'Finding something should be easy.'}
        </h1>
        <p style="color:var(--muted);font-size:16px;max-width:600px;">{sub}</p>
      </div>
    </section>
    """)

    with container():
        with ui.element("div").classes("form-shell"):
            # Title
            with ui.element("div").classes("form-field"):
                ui.html('<label for="fld-title">Title</label>')
                title_in = ui.input(placeholder="e.g. AirPods Pro (2nd Gen)").props("borderless").classes("")
                title_in.classes("form-field-input")

            with ui.element("div").classes("form-row"):
                with ui.element("div").classes("form-field"):
                    ui.html('<label for="fld-cat">Category</label>')
                    cat_sel = ui.select(
                        options={c["id"]: c["label"] for c in CATEGORIES},
                        value="electronics",
                    ).props("borderless")
                with ui.element("div").classes("form-field"):
                    ui.html('<label for="fld-loc">Location</label>')
                    loc_sel = ui.select(
                        options=list(LOCATIONS.keys()),
                        value=list(LOCATIONS.keys())[0],
                    ).props("borderless")

            with ui.element("div").classes("form-row"):
                with ui.element("div").classes("form-field"):
                    ui.html('<label for="fld-urgency">Urgency</label>')
                    urgency_sel = ui.select(
                        options={"low": "Low", "medium": "Medium", "high": "High"},
                        value="medium",
                    ).props("borderless")
                with ui.element("div").classes("form-field"):
                    ui.html('<label for="fld-bounty">Bounty (₹, optional)</label>')
                    bounty_in = ui.number(value=0, min=0, max=5000).props("borderless")

            with ui.element("div").classes("form-field"):
                ui.html('<label for="fld-desc">Description</label>')
                desc_in = ui.textarea(
                    placeholder="Colour, distinguishing marks, contents, approximate time…"
                ).props("borderless")

            with ui.element("div").classes("form-field"):
                ui.html('<label for="fld-tags">Tags (comma separated)</label>')
                tags_in = ui.input(
                    placeholder="white, audio, hinge-scuff"
                ).props("borderless")

            # Save listing
            def submit():
                title_val = (title_in.value or "").strip()
                desc_val = (desc_in.value or "").strip()
                if not title_val or len(title_val) < 3:
                    toast_err("Add a title at least 3 characters long.")
                    return
                if not desc_val or len(desc_val) < 20:
                    toast_err("Please add at least 20 characters describing the item.")
                    return
                item_id = f"lst_{uuid.uuid4().hex[:10]}"
                coords = LOCATIONS.get(loc_sel.value, [28.545, 77.1926])
                tag_list = [t.strip().lower() for t in (tags_in.value or "").split(",") if t.strip()]
                listing = {
                    "id": item_id,
                    "kind": kind,
                    "title": title_val,
                    "category": cat_sel.value or "other",
                    "description": desc_val,
                    "location": loc_sel.value or "Unknown",
                    "coordinates": coords,
                    "tags": tag_list[:8],
                    "urgency": urgency_sel.value or "medium",
                    "bounty": int(bounty_in.value or 0),
                    "status": "open",
                    "owner_tag": "BLUE-FOX-42",
                    "owner_id": "you",
                    "created_at": datetime.now(timezone.utc).isoformat(),
                    "color": "emerald",
                }
                import asyncio
                asyncio.create_task(_persist(listing))

            ui.button("Publish report", on_click=submit).classes("btn btn-primary btn-lg btn-block").props("no-caps")


async def _persist(listing: dict):
    rows = await storage.get_listings()
    rows.insert(0, listing)
    await storage.save_listings(rows)
    prof = await storage.get_profile()
    prof["xp"] = prof.get("xp", 0) + 20
    badges = prof.get("badges", [])
    for b in ("first_report", "finder" if listing["kind"] == "found" else None):
        if b and b not in badges:
            badges.append(b)
    prof["badges"] = badges
    await storage.save_profile(prof)
    toast_ok("Report published — thank you.")
    ui.navigate.to(f"/item/{listing['id']}")


@ui.page("/report/lost")
async def report_lost():
    await boot()
    with page("report-lost"):
        _report_form("lost")


@ui.page("/report/found")
async def report_found():
    await boot()
    with page("report-found"):
        _report_form("found")