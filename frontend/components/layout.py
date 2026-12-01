"""
Shared layout: head injection, global header, global footer.

Mounting strategy:

    ui.html(...) inside a wrapper div gives us a *native* NiceGUI element
    that participates in NiceGUI's lifecycle correctly. It is rendered on
    first paint, survives navigations, and is never duplicated because the
    wrapper is created fresh per page render.

    The header is position:sticky and lives in normal document flow, so no
    padding-top hack is required on .page-main and no width transition can
    cause a scroll jump.
"""
from __future__ import annotations

from contextlib import contextmanager

from nicegui import ui

from config import APP_NAME
from components.icons import svg


_HEAD = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Oxanium:wght@300;400;500;600;700;800&family=Fraunces:ital,opsz,wght@1,9..144,400;1,9..144,500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">
<link rel="stylesheet" href="/static/css/app.css?v=133">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
<script src="/static/js/animations.js" defer></script>
<script src="/static/js/map.js" defer></script>
"""

NAV = [
    ("/listings", "Browse", "browse"),
    ("/map", "Campus Map", "map"),
    ("/community", "Community", "community"),
    ("/report/lost", "Report Lost", "report-lost"),
    ("/report/found", "Report Found", "report-found"),
]


def _logo_html() -> str:
    return f"""
    <a href="/" class="logo magnetic" aria-label="{APP_NAME} home">
        <span class="logo-mark">
            <svg width="16" height="16" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
              <path d="M11 4a7 7 0 1 0 4.3 12.5l3.6 3.6 1.4-1.4-3.6-3.6A7 7 0 0 0 11 4Zm0 2a5 5 0 1 1 0 10 5 5 0 0 1 0-10Z" fill="currentColor"/>
            </svg>
        </span>
        <span class="logo-text">Foundry</span>
    </a>
    """


def _header_html(active: str) -> str:
    links = "".join(
        f'<a href="{href}" class="nav-link magnetic{" is-active" if key == active else ""}">{label}</a>'
        for href, label, key in NAV
    )
    return f"""
    <header id="__foundry_header" class="site-header" role="banner">
      <div class="header-inner">
        {_logo_html()}
        <nav class="nav" aria-label="Primary">{links}</nav>
        <div class="header-spacer"></div>
        <div class="header-cta">
          <a href="/profile" class="nav-link magnetic" aria-label="Profile">Profile</a>
          <a href="/report/lost" class="btn btn-primary btn-sm magnetic">
            Report an item
            {svg("arrow-up-right", 14)}
          </a>
        </div>
      </div>
    </header>
    """


def _footer_html() -> str:
    return f"""
    <footer class="site-footer" role="contentinfo">
      <div class="container footer-inner">
        <div class="footer-brand">
          {_logo_html()}
          <p class="footer-tag">A calmer way to reunite lost things with their people.</p>
          <p class="footer-note">Physical fallback: Lost &amp; Found Centre, Admin Block, ground floor. Mon–Sat, 10–6.</p>
        </div>
        <div class="footer-cols">
          <div>
            <h4>Product</h4>
            <a href="/listings">Browse items</a>
            <a href="/map">Campus map</a>
            <a href="/community">Community</a>
            <a href="/profile">Profile</a>
          </div>
          <div>
            <h4>Report</h4>
            <a href="/report/lost">Lost an item</a>
            <a href="/report/found">Found an item</a>
            <a href="/verify">Verify your ID</a>
            <a href="/fallback">Unclaimed items</a>
          </div>
          <div>
            <h4>Tools</h4>
            <a href="/assistant">AI assistant</a>
            <a href="/photo-match">Photo match</a>
            <a href="/fallback">Physical handover</a>
            <a href="/profile#reset">Reset demo</a>
          </div>
        </div>
      </div>
      <div class="container footer-bottom">
        <span>© {APP_NAME} · Campus demo · All local data lives in your browser</span>
        <span class="footer-chip">Backend: FastAPI · API client wired to http://localhost:8000</span>
      </div>
    </footer>
    """


def inject_head() -> None:
    ui.add_head_html(_HEAD)


def header(active: str = "") -> None:
    """
    Header is a native NiceGUI element rendered server-side.

    - `ui.html()` inside `ui.element()` participates in NiceGUI lifecycle.
    - Header has id="__foundry_header" for CSS targeting.
    - The `<header>` itself is `position: sticky` — its own geometry is
      stable; only color/blur/shadow transition on scroll.
    """
    with ui.element("div").classes("foundry-header-slot"):
        ui.html(_header_html(active))


def footer() -> None:
    with ui.element("div").classes("foundry-footer-slot"):
        ui.html(_footer_html())


@contextmanager
def page(active: str = "", full_bleed: bool = False):
    inject_head()
    header(active)
    cls = "page-main" + (" full-bleed" if full_bleed else "")
    with ui.element("div").classes(cls):
        yield
    footer()


def container(cls: str = ""):
    return ui.element("div").classes("container " + cls)


def section_label(text: str, extra: str = "") -> None:
    ui.html(f'<div class="eyebrow {extra}">{text}</div>')


def spacer(h: str = "48px") -> None:
    ui.html(f'<div style="height:{h}"></div>')