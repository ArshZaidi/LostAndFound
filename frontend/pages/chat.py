from __future__ import annotations

from datetime import datetime, timezone

from nicegui import ui

from components.layout import page, container
from components.seed_loader import boot
from services import storage


@ui.page("/chat/{item_id}")
async def chat(item_id: str):
    await boot()
    listings = await storage.get_listings()
    item = next((l for l in listings if l["id"] == item_id), None)
    if not item:
        with page("browse"):
            ui.html('<div class="container section"><h1 class="display-3">Chat not found.</h1><a href="/listings" class="btn btn-primary" style="margin-top:24px;">Back to listings</a></div>')
        return

    chats = await storage.get_chats()
    thread = chats.get(item_id, [])

    with page("browse", full_bleed=False):
        ui.html(f"""
        <section class="section-sm">
          <div class="container">
            <a href="/item/{item_id}" class="back-link">← Back to item</a>
            <div class="eyebrow">Private chat</div>
            <h1 class="display-3" style="margin:12px 0 8px;font-size:32px;">{item.get('title','')}</h1>
            <p style="color:var(--muted);font-size:14px;">
              Chatting with #{item.get('owner_tag','')} — contact details stay private.
              Coordinate a handover, agree on a time, done.
            </p>
          </div>
        </section>
        """)

        with container():
            ui.html(f"""
            <div class="chat-shell">
              <div class="chat-list">
                <div class="chat-list-head">Conversation</div>
                <div style="padding:16px;display:flex;flex-direction:column;gap:14px;">
                  <div style="display:flex;gap:12px;align-items:center;">
                    <div class="post-avatar" style="background:var(--emerald);">{item.get('owner_tag','?')[:2]}</div>
                    <div>
                      <div style="font-weight:700;font-size:14px;">#{item.get('owner_tag','')}</div>
                      <div style="font-size:11px;color:var(--muted);">{item.get('kind','').title()} · {item.get('location','')}</div>
                    </div>
                  </div>
                  <div style="padding:14px;background:var(--ivory);border:1px solid var(--line);border-radius:10px;font-size:12px;color:var(--ink-2);line-height:1.6;">
                    <strong style="display:block;margin-bottom:4px;color:var(--muted);letter-spacing:0.08em;text-transform:uppercase;font-size:10px;">Item snapshot</strong>
                    {item.get('description','')[:160]}…
                  </div>
                  <a href="/item/{item_id}" class="btn btn-ghost btn-block btn-sm">View full item</a>
                </div>
              </div>
              <div class="chat-thread">
                <div class="chat-thread-head">
                  <div class="post-avatar">{item.get('owner_tag','?')[:2]}</div>
                  <div>
                    <div style="font-weight:700;font-size:14px;">#{item.get('owner_tag','')}</div>
                    <div style="font-size:11px;color:var(--muted);">Encrypted-looking, private, non-phone</div>
                  </div>
                </div>
                <div class="chat-messages" id="chat-messages"></div>
                <div class="chat-input-row">
                  <input id="chat-input" placeholder="Type a message…" style="flex:1;padding:12px 16px;border:1px solid var(--line);border-radius:10px;font-family:var(--font);font-size:14px;background:var(--ivory);outline:none;" />
                  <button class="btn btn-primary" id="chat-send" type="button">Send</button>
                </div>
              </div>
            </div>
            """)

    # Render initial messages
    for m in thread:
        _render_message(m, me=(m.get("from") == "you"))

    async def send():
        raw = await ui.run_javascript(
            "(() => { const i = document.getElementById('chat-input'); const v = i.value; i.value = ''; return v; })()",
            timeout=3.0,
        )
        text = (raw or "").strip()
        if not text:
            return
        msg = {
            "id": f"m_{datetime.now().timestamp()}",
            "from": "you",
            "text": text,
            "at": datetime.now(timezone.utc).isoformat(),
        }
        chats = await storage.get_chats()
        chats.setdefault(item_id, []).append(msg)
        await storage.save_chats(chats)
        _render_message(msg, me=True)
        # Auto-reply (demo, deterministic — no fake backend promise)
        reply = _auto_reply(text)
        if reply:
            reply_msg = {
                "id": f"m_{datetime.now().timestamp()}_r",
                "from": "them",
                "text": reply,
                "at": datetime.now(timezone.utc).isoformat(),
            }
            chats[item_id].append(reply_msg)
            await storage.save_chats(chats)
            _render_message(reply_msg, me=False)

    ui.on("chat-send-event", lambda e: send())
    ui.run_javascript(
        "document.getElementById('chat-send')?.addEventListener('click', () => emitEvent('chat-send-event', {}));"
        "document.getElementById('chat-input')?.addEventListener('keydown', (e) => { if (e.key === 'Enter') emitEvent('chat-send-event', {}); });"
    )


def _render_message(msg: dict, me: bool) -> None:
    cls = "me" if me else "them"
    text = (msg.get("text") or "").replace("<", "&lt;").replace(">", "&gt;")
    ui.run_javascript(f"""
      (() => {{
        const box = document.getElementById('chat-messages');
        if (!box) return;
        const el = document.createElement('div');
        el.className = 'msg {cls}';
        el.innerHTML = `{text}<span class="msg-time">{_short(msg.get('at',''))}</span>`;
        box.appendChild(el);
        box.scrollTop = box.scrollHeight;
      }})();
    """)


def _short(iso: str) -> str:
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return dt.strftime("%H:%M")
    except Exception:
        return ""


def _auto_reply(text: str) -> str:
    t = text.lower()
    if "meet" in t or "when" in t or "time" in t:
        return "I can do 6 PM today at the cafeteria quad. Works for you?"
    if "where" in t or "location" in t:
        return "The quad by the trees is easiest. I'll wait near the notice board."
    if "thank" in t:
        return "Of course — really glad it turned up. See you soon."
    if "describe" in t or "detail" in t:
        return "Sure — can you describe one distinguishing detail only the owner would know?"
    return "Got it. Let me check and get back to you shortly."