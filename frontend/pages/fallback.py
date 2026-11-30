from __future__ import annotations

from nicegui import ui

from components.layout import page, container
from components.icons import svg
from components.seed_loader import boot


@ui.page("/fallback")
async def fallback():
    await boot()

    with page("browse"):
        ui.html("""
        <section class="section-sm">
          <div class="container">
            <a href="/" class="back-link">← Back</a>
            <div class="eyebrow">Physical fallback</div>
            <h1 class="display-3" style="margin:16px 0 12px;">When digital isn't enough.</h1>
            <p style="color:var(--muted);font-size:16px;max-width:620px;">
              Foundry is a coordination layer — not a warehouse. Unclaimed items
              always have a physical home on campus. Here's exactly how to use it.
            </p>
          </div>
        </section>
        """)

        with container():
            ui.html(f"""
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;">
              <div class="sidebar-card">
                <div class="eyebrow" style="margin-bottom:12px;">If you found an item</div>
                <ol style="padding-left:20px;font-size:14px;line-height:1.8;color:var(--ink-2);">
                  <li>Keep it in a safe place for up to 7 days while you wait for a match.</li>
                  <li>Respond to chat messages promptly — a single message can resolve a case.</li>
                  <li>If unclaimed after 7 days, hand it over to the Lost &amp; Found Centre with a short note describing where you found it.</li>
                  <li>Do not hand items to individuals without matching through Foundry first.</li>
                </ol>
              </div>
              <div class="sidebar-card">
                <div class="eyebrow" style="margin-bottom:12px;">If you lost an item</div>
                <ol style="padding-left:20px;font-size:14px;line-height:1.8;color:var(--ink-2);">
                  <li>Report on Foundry — a report is your best chance of a match.</li>
                  <li>Check chat and notifications regularly in the first 48 hours.</li>
                  <li>After 7 days, visit the Lost &amp; Found Centre in person with a valid campus ID.</li>
                  <li>For high-value items, also report to Campus Security.</li>
                </ol>
              </div>
            </div>

            <div class="sidebar-card" style="margin-top:24px;">
              <h4>Lost &amp; Found Centre</h4>
              <div class="detail-row">
                <div class="detail-row-icon">{svg('map-pin', 16)}</div>
                <div class="detail-row-body">
                  <div class="label">Location</div>
                  <div class="value">Admin Block, Ground Floor · Room G-04</div>
                </div>
              </div>
              <div class="detail-row">
                <div class="detail-row-icon">{svg('clock', 16)}</div>
                <div class="detail-row-body">
                  <div class="label">Hours</div>
                  <div class="value">Mon – Sat · 10:00 – 18:00 (extended to 20:00 this week)</div>
                </div>
              </div>
              <div class="detail-row">
                <div class="detail-row-icon">{svg('shield', 16)}</div>
                <div class="detail-row-body">
                  <div class="label">Bring</div>
                  <div class="value">A valid campus ID and, if possible, one detail only the owner would know.</div>
                </div>
              </div>
              <div class="detail-row">
                <div class="detail-row-icon">{svg('check', 16)}</div>
                <div class="detail-row-body">
                  <div class="label">Security hotline</div>
                  <div class="value">Ext. 4400 (staffed 24/7)</div>
                </div>
              </div>
            </div>

            <div class="sidebar-card" style="margin-top:24px;background:var(--emerald-soft);border-color:var(--emerald);">
              <h4 style="color:var(--emerald);">What the Centre does with unclaimed items</h4>
              <p style="font-size:14px;line-height:1.75;color:var(--ink-2);">
                Unclaimed items are held for 30 days, catalogued, and if still unclaimed
                after that, either returned to the reporting finder, donated to the campus
                community store, or disposed of per campus policy. Every item handed in
                gets a physical receipt you can present on collection.
              </p>
            </div>

            <div style="margin-top:32px;display:flex;gap:12px;flex-wrap:wrap;">
              <a href="/listings" class="btn btn-primary">Browse listings</a>
              <a href="/community" class="btn btn-ghost">Community dashboard</a>
              <a href="/" class="btn btn-ghost">Back to home</a>
            </div>
            """)