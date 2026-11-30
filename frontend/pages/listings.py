from __future__ import annotations

from nicegui import ui

from components.layout import page, container
from components.item_card import render_card
from components.seed_loader import boot
from components.ui import empty_state
from services import storage


CATEGORIES = [
    ("all", "All"), ("electronics", "Electronics"), ("books", "Books"),
    ("keys", "Keys"), ("clothing", "Clothing"), ("bags", "Bags"),
    ("id-cards", "ID Cards"), ("accessories", "Accessories"),
    ("sports", "Sports"), ("other", "Other"),
]


@ui.page("/listings")
async def listings(q: str = "", cat: str = "", kind: str = "", urgency: str = "", sort: str = "recent"):
    await boot()
    all_listings = await storage.get_listings()

    state = {
        "q": q, "cat": cat or "all", "kind": kind or "all",
        "urgency": urgency or "all", "sort": sort or "recent",
    }

    with page("browse"):
        ui.html(f"""
        <section class="section-sm">
          <div class="container">
            <a href="/" class="back-link">← Back to home</a>
            <div class="eyebrow">Browse everything</div>
            <h1 class="display-3" style="margin:16px 0 12px;">The campus Lost &amp; Found, indexed.</h1>
            <p style="color:var(--muted);font-size:16px;max-width:600px;">
              Every listing is tagged for private identity. Search by keyword, filter by
              category and urgency, then open an item to start a private chat.
            </p>
          </div>
        </section>
        """)

        with container():
            # filter bar
            with ui.element("div").classes("filter-bar"):
                ui.html('<span class="filter-label">Search</span>')
                search_in = ui.input(placeholder="Casio, library, AirPods…").props("outlined dense").classes("filter-input")
                search_in.value = state["q"]

                ui.html('<span class="filter-label" style="margin-left:16px;">Kind</span>')
                kind_row = ui.element("div").classes("chip-row")
                with kind_row:
                    for val, label in [("all", "All"), ("lost", "Lost"), ("found", "Found")]:
                        ui.html(
                            f'<button class="chip{" is-active" if state["kind"]==val else ""}" data-kind="{val}">{label}</button>'
                        )

                ui.html('<span class="filter-label" style="margin-left:16px;">Sort</span>')
                sort_sel = ui.select(
                    options={"recent": "Newest", "urgent": "Most urgent", "bounty": "Highest bounty"},
                    value=state["sort"],
                ).props("outlined dense").classes("filter-input")

            # category chips
            with ui.element("div").classes("chip-row").style("margin-bottom:24px;"):
                for cid, label in CATEGORIES:
                    ui.html(
                        f'<button class="chip{" is-active" if state["cat"]==cid else ""}" '
                        f'data-cat="{cid}">{label}</button>'
                    )

        # results
        results_container = ui.element("div").classes("container")

        def filtered():
            rows = list(all_listings)
            if state["q"]:
                ql = state["q"].lower()
                rows = [r for r in rows if ql in r.get("title", "").lower()
                        or ql in r.get("description", "").lower()
                        or ql in r.get("location", "").lower()
                        or any(ql in t for t in r.get("tags", []))]
            if state["cat"] != "all":
                rows = [r for r in rows if r.get("category") == state["cat"]]
            if state["kind"] != "all":
                rows = [r for r in rows if r.get("kind") == state["kind"]]
            if state["urgency"] != "all":
                rows = [r for r in rows if r.get("urgency") == state["urgency"]]
            if state["sort"] == "urgent":
                order = {"high": 0, "medium": 1, "low": 2}
                rows.sort(key=lambda r: order.get(r.get("urgency", "low"), 3))
            elif state["sort"] == "bounty":
                rows.sort(key=lambda r: r.get("bounty", 0) or 0, reverse=True)
            else:
                rows.sort(key=lambda r: r.get("created_at", ""), reverse=True)
            return rows

        @ui.refreshable
        def grid():
            rows = filtered()
            ui.html(
                f'<div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:20px;">'
                f'<div class="eyebrow">Showing {len(rows)} of {len(all_listings)}</div>'
                f'<a href="/map" class="chip">See on map →</a>'
                f"</div>"
            )
            if not rows:
                empty_state(
                    "Nothing here yet",
                    "Try a broader search, or be the first to report this item.",
                    "Report an item", "/report/lost",
                )
                return
            ui.html('<div class="item-grid">')
            for r in rows:
                render_card(r)
            ui.html("</div>")

        def refresh():
            grid.refresh()
            # re-apply chip active classes
            ui.run_javascript(
                f"document.querySelectorAll('.chip[data-cat]').forEach(c => "
                f"c.classList.toggle('is-active', c.dataset.cat === '{state['cat']}'));"
                f"document.querySelectorAll('.chip[data-kind]').forEach(c => "
                f"c.classList.toggle('is-active', c.dataset.kind === '{state['kind']}'));"
            )

        def on_chip_click(e):
            target = e.args
            if target and target.get("cat") is not None:
                state["cat"] = target["cat"]
            if target and target.get("kind") is not None:
                state["kind"] = target["kind"]
            refresh()

        ui.on("chip-click", on_chip_click)
        # attach handlers via client-side listeners
        ui.run_javascript("""
        document.querySelectorAll('.chip[data-cat]').forEach(btn => {
          btn.addEventListener('click', () => {
            emitEvent('chip-click', {cat: btn.dataset.cat});
          });
        });
        document.querySelectorAll('.chip[data-kind]').forEach(btn => {
          btn.addEventListener('click', () => {
            emitEvent('chip-click', {kind: btn.dataset.kind});
          });
        });
        """)

        def on_search_change(e):
            state["q"] = e.value or ""
            grid.refresh()

        search_in.on_value_change(on_search_change)

        def on_sort_change(e):
            state["sort"] = e.value or "recent"
            grid.refresh()

        sort_sel.on_value_change(on_sort_change)

        with results_container:
            grid()