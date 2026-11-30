from __future__ import annotations

import json

from nicegui import ui

from components.layout import page, container
from components.icons import svg
from components.seed_loader import boot
from services import storage
from config import CAMPUS_CENTER, CAMPUS_ZOOM


@ui.page("/map")
async def map_page():
    await boot()
    listings = await storage.get_listings()

    ui.html("""
    <section class="section-sm">
      <div class="container">
        <a href="/" class="back-link">← Back</a>
        <div class="eyebrow">Campus map</div>
        <h1 class="display-3" style="margin:16px 0 12px;">See what's lost — and found — around you.</h1>
        <p style="color:var(--muted);font-size:16px;max-width:600px;">
          An interactive view of every open report on campus. Click a marker to open
          the item, filter by kind or category from the sidebar.
        </p>
      </div>
    </section>
    """)

    with container():
        ui.html("""
        <div class="map-shell">
          <aside class="map-sidebar">
            <div class="eyebrow" style="margin-bottom:14px;">Filter</div>
            <div class="chip-row" id="map-kind-chips" style="margin-bottom:16px;">
              <button class="chip is-active" data-kind="all">All</button>
              <button class="chip" data-kind="lost">Lost</button>
              <button class="chip" data-kind="found">Found</button>
            </div>
            <div class="eyebrow" style="margin-bottom:12px;">Category</div>
            <div class="chip-row" id="map-cat-chips">
              <button class="chip is-active" data-cat="all">All</button>
              <button class="chip" data-cat="electronics">Electronics</button>
              <button class="chip" data-cat="accessories">Accessories</button>
              <button class="chip" data-cat="id-cards">ID Cards</button>
              <button class="chip" data-cat="bags">Bags</button>
              <button class="chip" data-cat="books">Books</button>
              <button class="chip" data-cat="keys">Keys</button>
            </div>
            <div style="margin-top:24px;font-size:12px;color:var(--muted);line-height:1.6;">
              <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">
                <span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:var(--vermilion);"></span> Lost
              </div>
              <div style="display:flex;align-items:center;gap:8px;">
                <span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:var(--emerald);"></span> Found
              </div>
            </div>
            <div style="margin-top:24px;font-size:12px;color:var(--muted);line-height:1.7;">
              <strong style="color:var(--ink);">Tip:</strong> Scroll to zoom, click any
              marker for a summary and a link to its full page.
            </div>
          </aside>
          <div class="map-canvas">
            <div id="campus-map"></div>
          </div>
        </div>
        """)

    markers = [
        {
            "id": l["id"], "title": l.get("title", ""), "kind": l.get("kind", "found"),
            "location": l.get("location", ""), "coordinates": l.get("coordinates", CAMPUS_CENTER),
            "category": l.get("category", "other"),
        }
        for l in listings
    ]
    ui.run_javascript(
        f"window.__foundryWaitForMap('campus-map', {json.dumps(markers)}, "
        f"{{center: {json.dumps(CAMPUS_CENTER)}, zoom: {CAMPUS_ZOOM}}});"
    )

    # Filter chips (client-side: hide/show markers by re-rendering map markers)
    ui.run_javascript("""
    (function(){
      let kind = 'all';
      let cat = 'all';
      const apply = () => {
        const el = document.getElementById('campus-map');
        if (!el || !el._leafletMap) return;
        const map = el._leafletMap;
        map.eachLayer(layer => {
          if (layer instanceof L.Marker) map.removeLayer(layer);
        });
        const all = window.__foundryMarkers || [];
        all.forEach(m => {
          if (kind !== 'all' && m.kind !== kind) return;
          if (cat !== 'all' && m.category !== cat) return;
          const isLost = m.kind === 'lost';
          const color = isLost ? '#E65336' : '#075B45';
          const icon = L.divIcon({
            className: 'foundry-marker',
            html: `<span style="display:block;width:22px;height:22px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:${color};border:3px solid #F5F0E6;box-shadow:0 4px 12px rgba(15,26,22,0.35);"></span>`,
            iconSize: [22, 22], iconAnchor: [11, 22]
          });
          const mk = L.marker(m.coordinates, {icon}).addTo(map);
          mk.bindPopup(`<div style="font-family:Oxanium;min-width:200px;"><div style="font-size:10px;letter-spacing:0.14em;text-transform:uppercase;color:${color};font-weight:700;margin-bottom:6px;">${isLost?'LOST':'FOUND'}</div><div style="font-size:14px;font-weight:700;color:#0F1A16;margin-bottom:6px;">${m.title}</div><div style="font-size:12px;color:#6B726A;margin-bottom:10px;">${m.location||''}</div><a href="/item/${m.id}" style="display:inline-block;padding:6px 12px;background:${color};color:#F5F0E6;border-radius:6px;text-decoration:none;font-size:12px;font-weight:600;">View item</a></div>`);
        });
      };
      // Cache marker data
      const iv = setInterval(() => {
        if (document.getElementById('campus-map') && document.getElementById('campus-map')._leafletMap) {
          clearInterval(iv);
          window.__foundryMarkers = [];
          // re-derive from Python-supplied data already stored on the map init
          // we need the marker list; pick it up from popups isn't feasible — so store on map element
          // Instead: store a hidden data source on the div.
          // Since we cannot access Python state from here, we rely on the popups that already exist.
          // Simple approach: read from a global we set below by re-emitting from Python.
          // Fallback: no-op if missing.
          apply();
        }
      }, 300);
      document.querySelectorAll('#map-kind-chips .chip').forEach(b => {
        b.addEventListener('click', () => {
          document.querySelectorAll('#map-kind-chips .chip').forEach(x => x.classList.remove('is-active'));
          b.classList.add('is-active');
          kind = b.dataset.kind;
          apply();
        });
      });
      document.querySelectorAll('#map-cat-chips .chip').forEach(b => {
        b.addEventListener('click', () => {
          document.querySelectorAll('#map-cat-chips .chip').forEach(x => x.classList.remove('is-active'));
          b.classList.add('is-active');
          cat = b.dataset.cat;
          apply();
        });
      });
    })();
    """)

    # Store markers globally for filters
    ui.run_javascript(f"window.__foundryMarkers = {json.dumps(markers)};")