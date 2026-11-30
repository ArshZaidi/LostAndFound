"""Reusable UI primitives that need to be interactive (real NiceGUI elements)."""
from __future__ import annotations

from nicegui import ui
from components.icons import svg


def toast_ok(msg: str) -> None:
    ui.notify(msg, type="positive", position="top", timeout=2400)


def toast_err(msg: str) -> None:
    ui.notify(msg, type="negative", position="top", timeout=3200)


def pill(text: str, tone: str = "muted") -> None:
    ui.html(f'<span class="pill pill-{tone}">{text}</span>')


def badge(text: str, kind: str = "found") -> None:
    cls = "badge badge-lost" if kind == "lost" else "badge badge-found"
    ui.html(f'<span class="{cls}">{text}</span>')


def category_chip(label: str) -> None:
    ui.html(f'<span class="cat-chip">{label}</span>')


def urgency_chip(level: str) -> None:
    map_label = {"high": "High urgency", "medium": "Medium urgency", "low": "Low"}
    ui.html(
        f'<span class="urgency urgency-{level}">'
        f'<span class="dot"></span>{map_label.get(level, level)}</span>'
    )


def stat_block(value: str, label: str) -> str:
    return (
        f'<div class="stat-block">'
        f'<div class="stat-value">{value}</div>'
        f'<div class="stat-label">{label}</div>'
        f"</div>"
    )


def empty_state(title: str, body: str, cta_label: str | None = None, cta_href: str | None = None) -> None:
    cta = ""
    if cta_label and cta_href:
        cta = f'<a class="btn btn-ghost" href="{cta_href}">{cta_label}</a>'
    ui.html(
        f"""
        <div class="empty-state">
          <div class="empty-mark">{svg("compass", 32)}</div>
          <h3>{title}</h3>
          <p>{body}</p>
          {cta}
        </div>
        """
    )


def loading_block(text: str = "Loading…") -> None:
    ui.html(
        f"""
        <div class="loading-block">
          <span class="spinner"></span>
          <span>{text}</span>
        </div>
        """
    )