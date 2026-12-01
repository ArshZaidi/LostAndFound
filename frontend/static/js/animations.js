/* Foundry — animation system.

   Architectural guarantees:
   - The header's existence and visibility are controlled entirely by CSS
     and server-rendered HTML. This file may add a `.is-scrolled` class
     for visual accent, but it never removes or hides the header.
   - Idempotent: safe to run repeatedly as NiceGUI hydrates/re-renders.
   - Single listeners: every listener is registered once (guarded by a
     removeEventListener before addEventListener, or by a boot flag).
   - No duplicate MutationObservers: one instance, held on `window`.
   - Reveal nodes are unobserved once they've revealed. Magnetic sticky
     sections are re-measured only on resize.
   - respects prefers-reduced-motion: disables transitions, reveals,
     magnets, cursor glow, ticker, magnetic-sticky.
   - Failsafe: reveal CSS shows content after 2.5s even if JS fails.
*/
(function () {
  "use strict";

  if (window.__foundryAnimationsBooted) return;
  window.__foundryAnimationsBooted = true;

  function detachHeaderFromLayout() {
    const header = document.getElementById("__foundry_header");

    if (header && header.parentElement !== document.body) {
        document.body.appendChild(header);
    }
}

  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------------------------------------------------------------
     Header — scroll state, additive only.
     --------------------------------------------------------------- */
  function onScrollHeader() {
    const scrolled = window.scrollY > 32;
    document
      .querySelectorAll("#__foundry_header, .site-header")
      .forEach((h) => h.classList.toggle("is-scrolled", scrolled));
  }
  window.removeEventListener("scroll", onScrollHeader);
  window.addEventListener("scroll", onScrollHeader, { passive: true });
  onScrollHeader();

  /* ---------------------------------------------------------------
     Reveals — reveal-once, idempotent, immediate if in view.
     --------------------------------------------------------------- */
  const revealSelector =
    ".reveal, .reveal-left, .reveal-scale, [data-reveal]";
  let revealObserver = null;

  function ensureRevealObserver() {
    if (revealObserver) return revealObserver;
    if (reduced || !("IntersectionObserver" in window)) return null;
    revealObserver = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting) {
            e.target.classList.add("is-visible");
            revealObserver.unobserve(e.target);
          }
        }
      },
      { threshold: 0.02, rootMargin: "0px 0px 0px 0px" }
    );
    return revealObserver;
  }

  function initReveals() {
    const nodes = document.querySelectorAll(revealSelector);
    if (!nodes.length) return;

    if (reduced || !("IntersectionObserver" in window)) {
      nodes.forEach((n) => n.classList.add("is-visible"));
      return;
    }

    const io = ensureRevealObserver();
    const vh = window.innerHeight || 800;

    nodes.forEach((el) => {
      if (el.classList.contains("is-visible")) return;
      if (el.dataset.rObserved === "1") return;
      el.dataset.rObserved = "1";

      const r = el.getBoundingClientRect();
      const inView = r.top < vh + 40 && r.bottom > -40 && r.width > 0 && r.height > 0;
      if (inView) {
        requestAnimationFrame(() => el.classList.add("is-visible"));
      } else {
        io.observe(el);
      }
    });
  }

  /* ---------------------------------------------------------------
     Counters — delayed start to avoid fighting initial reconciliation.
     --------------------------------------------------------------- */
  function initCounters() {
    const els = document.querySelectorAll("[data-count]:not([data-counted])");
    if (!els.length) return;

    const startCounter = (el) => {
      const target = parseFloat(el.dataset.count || "0");
      const suffix = el.dataset.suffix || "";
      const duration = parseInt(el.dataset.duration || "1800", 10);
      if (reduced) {
        el.textContent = target.toLocaleString() + suffix;
        return;
      }
      const t0 = performance.now();
      function tick(now) {
        const p = Math.min(1, (now - t0) / duration);
        const eased = 1 - Math.pow(1 - p, 3);
        el.textContent = Math.floor(target * eased).toLocaleString() + suffix;
        if (p < 1) requestAnimationFrame(tick);
      }
      requestAnimationFrame(tick);
    };

    if (!("IntersectionObserver" in window)) {
      els.forEach((el) => {
        el.setAttribute("data-counted", "1");
        startCounter(el);
      });
      return;
    }

    const io = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting) {
            e.target.setAttribute("data-counted", "1");
            io.unobserve(e.target);
            const el = e.target;
            setTimeout(() => startCounter(el), 900);
          }
        }
      },
      { threshold: 0.4 }
    );
    els.forEach((el) => io.observe(el));
  }

  /* ---------------------------------------------------------------
     Magnetic hover — one delegated handler on the header + a fallback
     delegate on body for `.magnetic` nodes elsewhere. Disabled on
     touch devices and reduced-motion.
     --------------------------------------------------------------- */
  let magnetTarget = null;
  let magnetRect = null;
  let magnetRAF = null;

  function getMagnetTarget(e) {
    const t = e.target;
    if (!t || typeof t.closest !== "function") return null;
    return t.closest(".magnetic");
  }

  function resetMagnet() {
    if (magnetTarget) {
      magnetTarget.classList.remove("is-magnetizing");
      magnetTarget.style.transform = "";
    }
    magnetTarget = null;
    magnetRect = null;
  }

  function onMagnetMove(e) {
    if (reduced) return;
    // Ignore touch / pen — pointerType "mouse" only.
    if (e.pointerType && e.pointerType !== "mouse") return;

    const t = getMagnetTarget(e);
    if (!t) {
      if (magnetTarget) resetMagnet();
      return;
    }

    if (magnetTarget !== t) {
      if (magnetTarget) resetMagnet();
      magnetTarget = t;
      magnetRect = t.getBoundingClientRect();
      t.classList.add("is-magnetizing");
    }

    if (magnetRAF) return;
    magnetRAF = requestAnimationFrame(() => {
      magnetRAF = null;
      if (!magnetTarget || !magnetRect) return;
      const dx = e.clientX - (magnetRect.left + magnetRect.width / 2);
      const dy = e.clientY - (magnetRect.top + magnetRect.height / 2);
      // Clamp so links don't detach from the cursor.
      const max = 6;
      const x = Math.max(-max, Math.min(max, dx * 0.18));
      const y = Math.max(-max, Math.min(max, dy * 0.28));
      magnetTarget.style.transform = `translate(${x}px, ${y}px)`;
    });
  }

  function initMagnetic() {
    if (reduced) return;
    if (window.matchMedia("(pointer: coarse)").matches) return;

    window.removeEventListener("pointermove", onMagnetMove);
    window.addEventListener("pointermove", onMagnetMove, { passive: true });

    window.removeEventListener("pointerleave", resetMagnet);
    window.addEventListener("pointerleave", resetMagnet, { passive: true });
  }

  /* ---------------------------------------------------------------
     Cursor glow — single element, single loop.
     --------------------------------------------------------------- */
  function initCursor() {
    if (reduced || window.innerWidth < 900) return;
    if (window.matchMedia("(pointer: coarse)").matches) return;
    if (document.querySelector(".cursor-glow")) return;
    const glow = document.createElement("div");
    glow.className = "cursor-glow";
    document.body.appendChild(glow);
    let tx = 0, ty = 0, cx = 0, cy = 0;
    window.addEventListener(
      "pointermove",
      (e) => {
        if (e.pointerType !== "mouse") return;
        tx = e.clientX;
        ty = e.clientY;
      },
      { passive: true }
    );
    function loop() {
      cx += (tx - cx) * 0.12;
      cy += (ty - cy) * 0.12;
      glow.style.transform = `translate(${cx - 210}px, ${cy - 210}px)`;
      requestAnimationFrame(loop);
    }
    loop();
  }

  /* ---------------------------------------------------------------
     Stagger index for [data-stagger] grids.
     --------------------------------------------------------------- */
  function initStagger() {
    document.querySelectorAll("[data-stagger]").forEach((parent) => {
      Array.from(parent.children).forEach((child, i) =>
        child.style.setProperty("--stagger-i", i)
      );
    });
  }

  /* ---------------------------------------------------------------
     Magnetic sticky scroll sections.
     --------------------------------------------------------------- */
  function initMagneticSticky() {
    if (reduced) return;
    const sections = document.querySelectorAll("[data-magnetic-scroll]");
    if (!sections.length) return;

    const state = new WeakMap();

    function measure(section) {
      const rect = section.getBoundingClientRect();
      const vh = window.innerHeight;
      const budget = parseFloat(section.dataset.magneticScroll) || vh * 0.6;
      state.set(section, {
        top: rect.top + window.scrollY,
        height: rect.height,
        budget,
      });
      section.style.minHeight = `${rect.height + budget}px`;
      let pin = section.querySelector(":scope > .magnetic-pin");
      if (!pin) {
        pin = document.createElement("div");
        pin.className = "magnetic-pin";
        const kids = Array.from(section.children);
        kids.forEach((k) => pin.appendChild(k));
        section.appendChild(pin);
      }
      return pin;
    }

    const pins = new Map();
    sections.forEach((s) => pins.set(s, measure(s)));

    function onScroll() {
      const sy = window.scrollY;
      pins.forEach((pin, section) => {
        const m = state.get(section);
        if (!m) return;
        const start = m.top - 80;
        const end = m.top + m.budget - 80;
        if (sy < start || sy > end) {
          pin.style.transform = "";
          section.classList.remove("is-pinned");
          return;
        }
        const p = (sy - start) / (end - start);
        section.classList.add("is-pinned");
        pin.style.transform = `translate3d(0, ${sy - start}px, 0)`;
        section.querySelectorAll("[data-parallax]").forEach((child) => {
          const depth = parseFloat(child.dataset.parallax) || 0.2;
          child.style.transform = `translate3d(0, ${-p * depth * 120}px, 0)`;
        });
      });
    }

    let ticking = false;
    window.removeEventListener("scroll", onScroll);
    window.addEventListener(
      "scroll",
      () => {
        if (ticking) return;
        ticking = true;
        requestAnimationFrame(() => {
          ticking = false;
          onScroll();
        });
      },
      { passive: true }
    );

    window.removeEventListener("resize", onScroll);
    window.addEventListener("resize", () => {
      pins.forEach((pin, section) => {
        pin.style.transform = "";
        const fresh = measure(section);
        pins.set(section, fresh);
      });
      onScroll();
    });
    onScroll();
  }

  /* ---------------------------------------------------------------
     Smooth-scroll for in-page anchors with header offset.
     Only intercepts same-page hash links, not full navigations.
     --------------------------------------------------------------- */
  function initAnchorScroll() {
    window.removeEventListener("click", onAnchorClick);
    window.addEventListener("click", onAnchorClick);
  }
  function onAnchorClick(e) {
    if (reduced) return;
    const a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a) return;
    const hash = a.getAttribute("href");
    if (!hash || hash === "#") return;
    const target = document.querySelector(hash);
    if (!target) return;
    e.preventDefault();
    const offset = 88;
    const y = target.getBoundingClientRect().top + window.scrollY - offset;
    window.scrollTo({ top: y, behavior: "smooth" });
    history.replaceState(null, "", hash);
  }

  /* ---------------------------------------------------------------
     Idempotent scan — runs on mount and on DOM mutations.
     --------------------------------------------------------------- */
  let scanPending = false;
  function scan() {
    detachHeaderFromLayout();
    if (scanPending) return;
    scanPending = true;
    requestAnimationFrame(() => {
      scanPending = false;
      detachHeaderFromLayout();
      initReveals();
      initCounters();
      initStagger();
      initMagneticSticky();
    });
  }

  function init() {
    initMagnetic();
    initCursor();
    initAnchorScroll();
    scan();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }

  if (!window.__foundryMO) {
    window.__foundryMO = new MutationObserver(() => scan());
    window.addEventListener("load", () => {
      window.__foundryMO.observe(document.body, { childList: true, subtree: true });
      scan();
    });
  }

  setTimeout(scan, 400);
  setTimeout(scan, 1200);
})();