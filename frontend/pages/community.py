from __future__ import annotations

from datetime import datetime, timezone

from nicegui import ui

from components.layout import page, container
from components.icons import svg
from components.seed_loader import boot
from services import storage


@ui.page("/community")
async def community():
    await boot()
    posts = await storage.get_posts()
    listings = await storage.get_listings()

    # Build hot topics from tag frequency
    freq: dict[str, int] = {}
    for l in listings:
        for t in l.get("tags", []):
            freq[t] = freq.get(t, 0) + 1
    hot = sorted(freq.items(), key=lambda kv: kv[1], reverse=True)[:8]

    # Leaderboard (a couple of demo users + you)
    lb = [
        {"name": "Arsh Kapoor", "initials": "AK", "xp": 340},
        {"name": "R. Mehta", "initials": "RM", "xp": 290},
        {"name": "J. Iyer", "initials": "JI", "xp": 240},
        {"name": "S. Nair", "initials": "SN", "xp": 180},
        {"name": "K. Bose", "initials": "KB", "xp": 150},
    ]

    posts_html = "".join(
        f"""
        <div class="post-card reveal {'is-announcement' if p.get('kind') == 'announcement' else ''}">
          <div class="post-head">
            <div class="post-avatar">{''.join([w[0] for w in p.get('author_name','?').split()][:2]).upper()}</div>
            <div style="flex:1;">
              <div class="post-author">{p.get('author_name','')}
                <span class="post-role {'official' if p.get('role') == 'Official' else ''}">{p.get('role','')}</span>
              </div>
              <div class="post-meta">#{p.get('author_tag','')} · {_rel(p.get('created_at',''))}</div>
            </div>
          </div>
          <div class="post-title">{p.get('title','')}</div>
          <div class="post-body">{p.get('body','')}</div>
        </div>
        """
        for p in posts
    )

    topics_html = "".join(
        f'<a href="/listings?q={t}" class="chip" style="text-decoration:none;">#{t} <span style="opacity:0.55;margin-left:4px;">{n}</span></a>'
        for t, n in hot
    )

    lb_html = "".join(
        f"""
        <div class="leaderboard-item">
          <span class="lb-rank">{i+1}</span>
          <span class="lb-avatar">{u['initials']}</span>
          <span class="lb-name">{u['name']}</span>
          <span class="lb-xp">{u['xp']} XP</span>
        </div>
        """
        for i, u in enumerate(lb)
    )

    with page("community"):
        ui.html("""
        <section class="section-sm">
          <div class="container">
            <a href="/" class="back-link">← Back</a>
            <div class="eyebrow">Community dashboard</div>
            <h1 class="display-3" style="margin:16px 0 12px;">A quiet feed for a noisy problem.</h1>
            <p style="color:var(--muted);font-size:16px;max-width:600px;">
              Announcements from campus ops, recovery stories from your peers,
              and the patterns we're seeing across the network.
            </p>
          </div>
        </section>
        """)

        with container():
            with ui.element("div").style("display:grid;grid-template-columns:1.6fr 1fr;gap:32px;") as grid:
                # main column
                with ui.element("div"):
                    ui.html('<div class="eyebrow" style="margin-bottom:16px;">Activity feed</div>')
                    ui.html(posts_html)

                    # composer
                    ui.html("""
                    <div class="sidebar-card" style="margin-top:24px;">
                      <h4>Share an update</h4>
                      <div class="form-field">
                        <input id="post-title" placeholder="What happened?" />
                      </div>
                      <div class="form-field">
                        <textarea id="post-body" placeholder="A short description — keep it kind and factual."></textarea>
                      </div>
                      <button class="btn btn-primary btn-block" id="post-submit" type="button">Post update</button>
                      <div class="form-help">Posted as #BLUE-FOX-42. No phone numbers, no addresses.</div>
                    </div>
                    """)

                # sidebar
                with ui.element("div"):
                    ui.html(f"""
                    <div class="sidebar-card">
                      <h4>Hot topics</h4>
                      <div class="chip-row">{topics_html}</div>
                    </div>
                    <div class="sidebar-card">
                      <h4>Top contributors</h4>
                      {lb_html}
                    </div>
                    <div class="sidebar-card">
                      <h4>Community stats</h4>
                      <div style="display:flex;flex-direction:column;gap:14px;">
                        <div style="display:flex;justify-content:space-between;font-size:13px;">
                          <span style="color:var(--muted);">Open reports</span>
                          <strong>{sum(1 for l in listings if l.get('status') == 'open')}</strong>
                        </div>
                        <div style="display:flex;justify-content:space-between;font-size:13px;">
                          <span style="color:var(--muted);">Resolved this term</span>
                          <strong>214</strong>
                        </div>
                        <div style="display:flex;justify-content:space-between;font-size:13px;">
                          <span style="color:var(--muted);">Median recovery</span>
                          <strong>8 min</strong>
                        </div>
                        <div style="display:flex;justify-content:space-between;font-size:13px;">
                          <span style="color:var(--muted);">Verification rate</span>
                          <strong>72%</strong>
                        </div>
                      </div>
                    </div>
                    <div class="sidebar-card">
                      <h4>Lost &amp; Found Centre</h4>
                      <p style="font-size:13px;color:var(--ink-2);line-height:1.65;">
                        Admin Block, ground floor. Mon–Sat 10–6.
                        Bring a valid campus ID for all collections.
                      </p>
                      <a href="/fallback" class="chip" style="margin-top:12px;">Fallback instructions →</a>
                    </div>
                    """)

        # composer submit
        async def submit_post():
            title = (await ui.run_javascript(
                "document.getElementById('post-title')?.value || ''", timeout=2.0
            )) or ""
            body = (await ui.run_javascript(
                "document.getElementById('post-body')?.value || ''", timeout=2.0
            )) or ""
            if not title.strip() or not body.strip():
                return
            posts = await storage.get_posts()
            posts.insert(0, {
                "id": f"post_{len(posts)+1}",
                "author_name": "Arsh Kapoor",
                "author_tag": "BLUE-FOX-42",
                "role": "Student",
                "kind": "activity",
                "title": title.strip(),
                "body": body.strip(),
                "created_at": datetime.now(timezone.utc).isoformat(),
            })
            await storage.save_posts(posts)
            ui.run_javascript("location.reload();")

        ui.on("post-submit-event", lambda e: submit_post())
        ui.run_javascript(
            "document.getElementById('post-submit')?.addEventListener('click', () => emitEvent('post-submit-event', {}));"
        )


def _rel(iso: str) -> str:
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        d = datetime.now(timezone.utc) - dt
        s = int(d.total_seconds())
        if s < 3600:
            return f"{s // 60}m ago"
        if s < 86400:
            return f"{s // 3600}h ago"
        return f"{s // 86400}d ago"
    except Exception:
        return ""