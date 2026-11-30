"""
LocalStorage service — versioned keys, JSON payloads, safe reads/writes.

Never used for: passwords, raw identity documents, or sensitive ID images.
Only demo data and *status flags* (e.g. verification_status) are persisted.
"""
from __future__ import annotations

import json
from typing import Any

from nicegui import ui

from config import STORAGE_NS


def k(name: str) -> str:
    return f"{STORAGE_NS}.{name}"


async def _get(key: str) -> Any:
    try:
        return await ui.run_javascript(
            f"""
            (() => {{
                try {{
                    const v = localStorage.getItem({json.dumps(key)});
                    return v === null ? null : JSON.parse(v);
                }} catch (e) {{ return null; }}
            }})()
            """,
            timeout=4.0,
        )
    except Exception:
        return None


async def _set(key: str, value: Any) -> None:
    payload = json.dumps(value)
    try:
        await ui.run_javascript(
            f"localStorage.setItem({json.dumps(key)}, {json.dumps(payload)});",
            timeout=4.0,
        )
    except Exception:
        pass


async def get(key: str, default: Any = None) -> Any:
    v = await _get(k(key))
    return default if v is None else v


async def set(key: str, value: Any) -> None:
    await _set(k(key), value)


async def remove(key: str) -> None:
    try:
        await ui.run_javascript(
            f"localStorage.removeItem({json.dumps(k(key))});", timeout=3.0
        )
    except Exception:
        pass


async def reset_demo() -> None:
    """Clear every key this app owns (namespace-scoped)."""
    prefix = json.dumps(STORAGE_NS + ".")
    try:
        await ui.run_javascript(
            f"""
            (() => {{
                const p = {prefix};
                const del = [];
                for (let i = 0; i < localStorage.length; i++) {{
                    const key = localStorage.key(i);
                    if (key && key.startsWith(p)) del.push(key);
                }}
                del.forEach(k => localStorage.removeItem(k));
                return del.length;
            }})()
            """,
            timeout=4.0,
        )
    except Exception:
        pass


# ----- Domain helpers -------------------------------------------------------

async def get_listings() -> list[dict]:
    return await get("listings", []) or []


async def save_listings(listings: list[dict]) -> None:
    await set("listings", listings)


async def get_profile() -> dict:
    return await get("profile", {}) or {}


async def save_profile(profile: dict) -> None:
    await set("profile", profile)


async def get_saved() -> list[str]:
    return await get("saved", []) or []


async def save_saved(ids: list[str]) -> None:
    await set("saved", ids)


async def get_chats() -> dict:
    return await get("chats", {}) or {}


async def save_chats(chats: dict) -> None:
    await set("chats", chats)


async def get_posts() -> list[dict]:
    return await get("posts", []) or []


async def save_posts(posts: list[dict]) -> None:
    await set("posts", posts)


async def get_verification() -> dict:
    return await get("verification", {"status": "unverified"}) or {"status": "unverified"}


async def save_verification(v: dict) -> None:
    await set("verification", v)


async def get_prefs() -> dict:
    return await get("prefs", {"reduce_motion": False, "theme": "light"}) or {}


async def save_prefs(p: dict) -> None:
    await set("prefs", p)