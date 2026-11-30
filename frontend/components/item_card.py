from __future__ import annotations

from datetime import datetime, timezone

from nicegui import ui


def _relative(iso: str) -> str:
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        d = datetime.now(timezone.utc) - dt
        s = int(d.total_seconds())
        if s < 60:
            return "just now"
        if s < 3600:
            return f"{s // 60}m ago"
        if s < 86400:
            return f"{s // 3600}h ago"
        if s < 604800:
            return f"{s // 86400}d ago"
        return dt.strftime("%b %d")
    except Exception:
        return ""


def card_html(item: dict) -> str:
    kind = item.get("kind", "found")
    title = item.get("title", "Untitled")
    cat = item.get("category", "other")
    loc = item.get("location", "")
    urgency = item.get("urgency", "low")
    bounty = item.get("bounty", 0) or 0
    tags = item.get("tags", [])[:3]
    rel = _relative(item.get("created_at", ""))
    color = item.get("color", "emerald")

    tag_html = "".join(f'<span class="tag">#{t}</span>' for t in tags)
    bounty_html = (
        f'<span class="bounty-pill">₹{bounty} bounty</span>' if bounty else ""
    )

    return f"""
    <a href="/item/{item['id']}" class="item-card" data-cat="{cat}" aria-label="{title}">
      <div class="item-media cat-{cat} tone-{color}">
        <div class="item-media-pattern"></div>
        <span class="kind-stamp kind-{kind}">{kind.upper()}</span>
        {bounty_html}
        <span class="item-media-glyph">{_glyph(cat)}</span>
      </div>
      <div class="item-body">
        <div class="item-meta-row">
          <span class="item-cat">{cat.replace('-', ' ')}</span>
          <span class="item-time">{rel}</span>
        </div>
        <h3 class="item-title">{title}</h3>
        <div class="item-loc">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 21s-7-6.2-7-11a7 7 0 1 1 14 0c0 4.8-7 11-7 11Zm0-8.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5Z"/></svg>
          {loc}
        </div>
        <div class="item-tags">{tag_html}</div>
        <div class="item-foot">
          <span class="item-urgency ur-{urgency}"><span class="dot"></span>{
            {'high': 'High', 'medium': 'Medium', 'low': 'Low'}.get(urgency, urgency)
          }</span>
          <span class="item-arrow">View →</span>
        </div>
      </div>
    </a>
    """


_GLYPHS = {
    "electronics": "◐",
    "books": "▭",
    "keys": "⚿",
    "clothing": "△",
    "bags": "▢",
    "id-cards": "▤",
    "accessories": "◉",
    "sports": "◎",
    "other": "◇",
}


def _glyph(cat: str) -> str:
    return _GLYPHS.get(cat, "◇")


def render_card(item: dict) -> None:
    ui.html(card_html(item))