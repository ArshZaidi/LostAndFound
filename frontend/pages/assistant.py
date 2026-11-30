from __future__ import annotations

from nicegui import ui

from components.layout import page, container
from components.icons import svg
from components.seed_loader import boot
from services import api, storage
from services.api import APIError


@ui.page("/assistant")
async def assistant():
    await boot()

    with page("browse"):
        ui.html("""
        <section class="section-sm">
          <div class="container">
            <a href="/" class="back-link">← Back</a>
            <div class="eyebrow">AI assistant</div>
            <h1 class="display-3" style="margin:16px 0 12px;">Talk to Foundry.</h1>
            <p style="color:var(--muted);font-size:16px;max-width:600px;">
              Describe what happened in plain language. The assistant will help
              you draft an incident summary and, if you want, generate a ticket.
              Your identity stays private — the tag does the talking.
            </p>
          </div>
        </section>
        """)

        with container():
            ui.html(f"""
            <div class="assistant-shell">
              <div class="assistant-head">
                <div class="assistant-head-icon">{svg('sparkles', 22)}</div>
                <div>
                  <h3>Foundry Assistant</h3>
                  <p>Answers with the backend's /api/assistant/respond endpoint when available.</p>
                </div>
              </div>
              <div class="assistant-messages" id="assistant-messages"></div>
              <div class="assistant-input-row">
                <input id="assistant-input" placeholder="e.g. I lost my blue Casio F-91W near Sports Complex this evening." />
                <button class="btn btn-primary" id="assistant-send" type="button">Send</button>
              </div>
            </div>
            <div id="assistant-ticket" style="margin-top:20px;"></div>
            """)

    state = {"messages": []}

    def push_message(text: str, who: str):
        cls = "me" if who == "user" else "them"
        ui.run_javascript(f"""
        (() => {{
          const box = document.getElementById('assistant-messages');
          if (!box) return;
          const el = document.createElement('div');
          el.className = 'msg {cls}';
          el.textContent = {repr(text)};
          box.appendChild(el);
          box.scrollTop = box.scrollHeight;
        }})();
        """)

    # seed first assistant message
    push_message(
        "Hi — I'm Foundry's assistant. Tell me what happened, and if you'd like a ticket "
        "I'll draft a full incident summary you can submit.",
        "assistant",
    )

    async def send():
        raw = await ui.run_javascript(
            "(() => { const i = document.getElementById('assistant-input'); const v = i.value; i.value = ''; return v; })()",
            timeout=3.0,
        )
        text = (raw or "").strip()
        if not text:
            return
        state["messages"].append({"role": "user", "content": text})
        push_message(text, "user")

        try:
            resp = await api.assistant_respond(state["messages"], {"user_tag": "BLUE-FOX-42"})
            reply = (resp or {}).get("message") or "(empty response)"
            state["messages"].append({"role": "assistant", "content": reply})
            push_message(reply, "assistant")
            suggestion = (resp or {}).get("suggestion")
            if suggestion:
                _render_suggestion(suggestion)
        except APIError as e:
            fallback = (
                "I can't reach the assistant backend right now. "
                "You can still report the item directly — I'd suggest a clear title, "
                "a category, the location, and at least one distinguishing detail "
                "(colour, engraving, contents). Want to open the report form?"
            )
            state["messages"].append({"role": "assistant", "content": fallback})
            push_message(fallback, "assistant")
            push_message(f"Backend: {e}", "assistant")

    def _render_suggestion(suggestion: dict):
        title = suggestion.get("title", "Draft ticket")
        desc = suggestion.get("description", "")
        cat = suggestion.get("category", "")
        loc = suggestion.get("location", "")
        kind = suggestion.get("kind", "lost")

        def create_ticket():
            import asyncio
            asyncio.create_task(_create_ticket(title, desc, cat, loc, kind))

        ui.html(f"""
        <div class="sidebar-card">
          <h4>Draft ticket</h4>
          <p style="font-size:14px;color:var(--ink-2);line-height:1.65;margin-bottom:8px;">
            <strong>{title}</strong><br/>{desc}
          </p>
          <p style="font-size:12px;color:var(--muted);">Category: {cat} · Location: {loc} · Kind: {kind}</p>
        </div>
        """)
        ui.button("Create ticket", on_click=create_ticket).classes("btn btn-primary").props("no-caps")

    async def _create_ticket(title, desc, cat, loc, kind):
        try:
            resp = await api.generate_ticket({
                "title": title, "description": desc,
                "category": cat, "location": loc, "kind": kind,
            })
            ui.notify(f"Ticket created: {resp.get('ticket_id','?')}", type="positive")
        except APIError as e:
            ui.notify(f"Could not create ticket: {e}", type="negative")

    ui.on("assistant-send-event", lambda e: send())
    ui.run_javascript(
        "document.getElementById('assistant-send')?.addEventListener('click', () => emitEvent('assistant-send-event', {}));"
        "document.getElementById('assistant-input')?.addEventListener('keydown', (e) => { if (e.key === 'Enter') emitEvent('assistant-send-event', {}); });"
    )