from __future__ import annotations

import asyncio

from nicegui import ui

from components.layout import page, container
from components.icons import svg
from components.item_card import render_card
from components.seed_loader import boot
from services import storage


@ui.page("/")
async def landing():
    await boot()
    listings = await storage.get_listings()
    recent = sorted(listings, key=lambda x: x.get("created_at", ""), reverse=True)[:3]
    lost_count = sum(1 for x in listings if x.get("kind") == "lost")
    found_count = sum(1 for x in listings if x.get("kind") == "found")

    with page("home", full_bleed=True):
        # ---------- HERO ----------
        ui.html(f"""
        <section class="hero">
          <div class="hero-bg"></div>
          <div class="container hero-inner">
            <div class="hero-copy">
              <div class="eyebrow reveal">Campus Lost &amp; Found · Reimagined</div>
              <h1 class="display-1 hero-title reveal">
                <span class="line-1">Lost things</span>
                <span class="line-2">find their <span class="accent">way</span> home.</span>
              </h1>
              <p class="hero-lede reveal">
                Foundry is a calmer, private, tag-based way for the campus
                to reunite lost belongings with their people. Report an item,
                match a find, and coordinate the return — no phone numbers,
                no public contact details, no drama.
              </p>
              <div class="hero-search reveal">
                {svg('search', 18)}
                <input id="hero-search-input" type="text" placeholder="Search electronics, wallet, ID card, Casio…" aria-label="Search items" />
                <button class="btn btn-primary" id="hero-search-btn" type="button">
                  Search
                  {svg('arrow-right', 14)}
                </button>
              </div>
              <div class="hero-ctas reveal">
                <a href="/report/lost" class="btn btn-accent btn-lg magnetic">
                  I lost something
                  {svg('arrow-up-right', 16)}
                </a>
                <a href="/report/found" class="btn btn-ghost btn-lg magnetic">
                  I found something
                </a>
              </div>
              <div class="hero-meta reveal">
                <div><div class="stat-value" data-count="{lost_count}">0</div><div class="stat-label">Open lost reports</div></div>
                <div><div class="stat-value" data-count="{found_count}">0</div><div class="stat-label">Found items waiting</div></div>
                <div><div class="stat-value" data-count="214" data-suffix="+">0</div><div class="stat-label">Reunited this term</div></div>
              </div>
            </div>
            <div class="hero-visual reveal-scale">
              <div class="hero-card hero-card-a">
                <div class="hero-card-head">
                  <div class="hero-card-avatar">RK</div>
                  <div>
                    <div class="hero-card-title">Casio F-91W · navy strap</div>
                    <div class="hero-card-sub">Lost · Sports Complex · 3h ago</div>
                  </div>
                </div>
                <div class="hero-card-body">Grandfather's watch, sent a report with tag #SLATE-HERON-3. 2 possible matches.</div>
                <div class="hero-card-tag">#casio-f91w</div>
              </div>
              <div class="hero-card hero-card-b">
                <div class="hero-card-head">
                  <div class="hero-card-avatar" style="background:var(--emerald-soft);color:var(--emerald)">AM</div>
                  <div>
                    <div class="hero-card-title">Found · student ID</div>
                    <div class="hero-card-sub">Cafeteria quad · 6m ago</div>
                  </div>
                </div>
                <div class="hero-card-body">Lanyard intact. Handed to security, waiting for claimant.</div>
                <div class="hero-card-tag">#id-mehta</div>
              </div>
              <div class="hero-card hero-card-c">
                <div class="hero-card-head">
                  <div class="hero-card-avatar" style="background:rgba(245,240,230,0.15);color:var(--ivory)">{svg('check', 14)}</div>
                  <div>
                    <div class="hero-card-title">Matched &amp; returned</div>
                    <div class="hero-card-sub">AirPods Pro · 12m ago</div>
                  </div>
                </div>
                <div class="hero-card-body">Verified handover through Foundry chat. +40 XP to finder.</div>
              </div>
            </div>
          </div>
        </section>
        """)

        # hero search interactivity
        def hero_search():
            val = ui.run_javascript(
                "document.getElementById('hero-search-input')?.value || ''",
                timeout=2.0,
            )
            # Use client-side nav to /listings (query gets picked up on the page)
            ui.run_javascript(
                f"const q = document.getElementById('hero-search-input')?.value || '';"
                f"window.location.href = '/listings' + (q ? '?q=' + encodeURIComponent(q) : '');"
            )

        ui.on("hero-search", hero_search)

        # ---------- TICKER ----------
        ui.html("""
        <div class="ticker">
          <div class="ticker-track">
            <span>Warm ivory</span><span>Deep emerald</span><span>Vermilion accents</span>
            <span>Private tags</span><span>No phone numbers</span><span>Campus-only</span>
            <span>AI-assisted matches</span><span>Verified handovers</span>
            <span>Warm ivory</span><span>Deep emerald</span><span>Vermilion accents</span>
            <span>Private tags</span><span>No phone numbers</span><span>Campus-only</span>
            <span>AI-assisted matches</span><span>Verified handovers</span>
          </div>
        </div>
        """)

        # ---------- STAT STRIP ----------
        with container():
            ui.html("""
            <section class="section-sm">
              <div class="stat-strip reveal">
                <div><div class="stat-value"><span data-count="214">0</span><span class="suffix">+</span></div><div class="stat-label">Items reunited</div></div>
                <div><div class="stat-value"><span data-count="1240">0</span><span class="suffix">+</span></div><div class="stat-label">Campus reports this year</div></div>
                <div><div class="stat-value"><span data-count="8">0</span><span class="suffix">m</span></div><div class="stat-label">Median recovery time</div></div>
                <div><div class="stat-value"><span data-count="98">0</span><span class="suffix">%</span></div><div class="stat-label">Verified handovers</div></div>
              </div>
            </section>
            """)

        # ---------- FEATURES ----------
        with container():
            ui.html("""
            <section class="section">
              <div class="section-head">
                <div class="section-head-text reveal">
                  <div class="eyebrow">How Foundry works</div>
                  <h2 class="display-3">A quiet, deliberate system<br/>for a very human problem.</h2>
                  <p>Every piece of the flow is designed to protect identity,
                     reduce noise, and make the actual handover easy.</p>
                </div>
              </div>
              <div class="feature-grid" data-stagger>
                <div class="feature reveal">
                  <div class="feature-icon">""" + svg("flag", 22) + """</div>
                  <h3>Report with context</h3>
                  <p>Photos, exact location, colour, distinguishing details —
                     everything a finder needs, without exposing you.</p>
                </div>
                <div class="feature reveal">
                  <div class="feature-icon">""" + svg("compass", 22) + """</div>
                  <h3>Match by tag, not number</h3>
                  <p>Every identity is a tag like #BLUE-FOX-42. Contact happens
                     through private, one-to-one chats inside Foundry.</p>
                </div>
                <div class="feature reveal">
                  <div class="feature-icon">""" + svg("sparkles", 22) + """</div>
                  <h3>AI-assisted matches</h3>
                  <p>Upload a photo of your lost item and the finder's photo —
                     our photo matcher compares them privately.</p>
                </div>
                <div class="feature reveal">
                  <div class="feature-icon">""" + svg("shield", 22) + """</div>
                  <h3>ID verification</h3>
                  <p>Verify a student ID via OCR without ever exposing the raw
                     document — only the yes/no status is shown.</p>
                </div>
                <div class="feature reveal">
                  <div class="feature-icon">""" + svg("map-pin", 22) + """</div>
                  <h3>Campus map view</h3>
                  <p>See where items were lost or found on an interactive
                     map. Filter by category, kind, and location.</p>
                </div>
                <div class="feature reveal">
                  <div class="feature-icon">""" + svg("check", 22) + """</div>
                  <h3>Physical fallback</h3>
                  <p>Unclaimed items route to the campus Lost &amp; Found Centre
                     within 7 days. Clear instructions, always.</p>
                </div>
              </div>
            </section>
            """)

        # ---------- CATEGORIES ----------
        with container():
            cats = [
                ("electronics", "Electronics", "device"),
                ("books", "Books", "book"),
                ("keys", "Keys", "key"),
                ("clothing", "Clothing", "shirt"),
                ("bags", "Bags", "bag"),
                ("id-cards", "ID Cards", "id"),
                ("accessories", "Accessories", "watch"),
                ("sports", "Sports", "ball"),
                ("other", "Other", "box"),
            ]
            from services.seed import SEED_LISTINGS
            counts = {c[0]: sum(1 for l in listings if l.get("category") == c[0]) for c in cats}
            tiles = "".join(
                f'<a href="/listings?cat={cid}" class="cat-tile reveal">'
                f'<div class="cat-tile-icon">{svg(icon, 18)}</div>'
                f'<div class="cat-tile-name">{label}</div>'
                f'<div class="cat-tile-count">{counts[cid]} items</div>'
                f"</a>"
                for cid, label, icon in cats
            )
            ui.html(f"""
            <section class="section-sm">
              <div class="section-head">
                <div class="section-head-text reveal">
                  <div class="eyebrow">Browse by category</div>
                  <h2 class="display-3">Start where it's natural.</h2>
                </div>
                <a href="/listings" class="btn btn-ghost magnetic">See everything {svg("arrow-right", 14)}</a>
              </div>
              <div class="cat-row" data-stagger>{tiles}</div>
            </section>
            """)

        # ---------- RECENT ----------
        with container():
            cards = "".join(_card_lite(l) for l in recent)
            ui.html(f"""
            <section class="section-sm">
              <div class="section-head">
                <div class="section-head-text reveal">
                  <div class="eyebrow">Recent on campus</div>
                  <h2 class="display-3">Freshly reported.</h2>
                </div>
                <a href="/listings" class="btn btn-ghost magnetic">All listings {svg("arrow-right", 14)}</a>
              </div>
              <div class="item-grid">{cards}</div>
            </section>
            """)

        # ---------- CTA ----------
        ui.html(f"""
        <section class="landing-cta">
          <div class="container landing-cta-inner">
            <div class="eyebrow is-center" style="color:var(--vermilion)">Ready when you are</div>
            <h2 class="display-2 reveal">Found is a feeling.</h2>
            <p class="reveal">Join the campus that already trusts Foundry with the small
               and big things they don't want to lose. Takes thirty seconds.</p>
            <div class="reveal" style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;">
              <a href="/report/lost" class="btn btn-accent btn-lg magnetic">Report a lost item</a>
              <a href="/report/found" class="btn btn-outline-light btn-lg magnetic">Report a found item</a>
            </div>
          </div>
        </section>
        """)


def _card_lite(item: dict) -> str:
    """Compact card markup used on the landing page."""
    kind = item.get("kind", "found")
    return f"""
    <a href="/item/{item['id']}" class="item-card">
      <div class="item-media cat-{item.get('category', 'other')}">
        <span class="kind-stamp kind-{kind}">{kind.upper()}</span>
        <span class="item-media-glyph">◐</span>
      </div>
      <div class="item-body">
        <div class="item-meta-row">
          <span class="item-cat">{item.get('category','').replace('-',' ')}</span>
          <span class="item-time">{item.get('location','')}</span>
        </div>
        <h3 class="item-title">{item.get('title','')}</h3>
        <div class="item-loc">{item.get('description','')[:70]}…</div>
      </div>
    </a>
    """