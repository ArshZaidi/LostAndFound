/* Foundry — scroll reveals, counters, header, cursor glow, magnetic buttons,
   magnetic sticky scroll sections. Safe across NiceGUI re-renders. */
(function () {
  "use strict";
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---------------------------------------------------------------
  // Reveals — idempotent, self-healing across re-renders
  // ---------------------------------------------------------------
  const REVEAL_SELECTOR =
    ".reveal, .reveal-left, .reveal-scale, [data-reveal]";

  let revealObserver = null;

  function ensureRevealObserver() {
    if (revealObserver) return revealObserver;
    if (reduced || !("IntersectionObserver" in window)) {
      // No motion: mark everything visible immediately.
      document.querySelectorAll(REVEAL_SELECTOR).forEach((el) =>
        el.classList.add("is-visible")
      );
      return null;
    }
    revealObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) {
            e.target.classList.add("is-visible");
            revealObserver.unobserve(e.target);
          }
        });
      },
      { threshold: 0.08, rootMargin: "0px 0px -6% 0px" }
    );
    return revealObserver;
  }

  function initReveals() {
    if (reduced || !("IntersectionObserver" in window)) {
      document.querySelectorAll(".reveal, .reveal-left, .reveal-scale")
        .forEach((el) => el.classList.add("is-visible"));
      return;
    }

    if (!revealObserver) {
      revealObserver = new IntersectionObserver(
        (entries) => {
          entries.forEach((e) => {
            if (e.isIntersecting) {
              e.target.classList.add("is-visible");
              revealObserver.unobserve(e.target);
            }
          });
        },
        { threshold: 0.02, rootMargin: "0px 0px 0px 0px" }
      );
    }

    document.querySelectorAll(".reveal, .reveal-left, .reveal-scale").forEach((el) => {
      if (el.classList.contains("is-visible")) return;
      if (el.dataset.rObserved === "1") return;
      el.dataset.rObserved = "1";

      // If already in viewport (or nearly), reveal on next frame — no observer round-trip
      const r = el.getBoundingClientRect();
      const vh = window.innerHeight || 800;
      const inView = r.top < vh + 40 && r.bottom > -40;
      if (inView) {
        // Use rAF so the class is committed before first paint.
        requestAnimationFrame(() => el.classList.add("is-visible"));
      } else {
        revealObserver.observe(el);
      }
    });
  }

  // ---------------------------------------------------------------
  // Counters
  // ---------------------------------------------------------------
  function initCounters() {
    const els = document.querySelectorAll("[data-count]:not([data-counted])");
    if (!els.length) return;
    els.forEach((el) => {
      const target = parseFloat(el.dataset.count || "0");
      const dur = parseInt(el.dataset.duration || "1800", 10);
      const suffix = el.dataset.suffix || "";
      const start = () => {
        if (reduced) {
          el.textContent = target.toLocaleString() + suffix;
          return;
        }
        const t0 = performance.now();
        function tick(now) {
          const p = Math.min(1, (now - t0) / dur);
          const eased = 1 - Math.pow(1 - p, 3);
          el.textContent =
            Math.floor(target * eased).toLocaleString() + suffix;
          if (p < 1) requestAnimationFrame(tick);
        }
        requestAnimationFrame(tick);
      };
      if (!("IntersectionObserver" in window)) {
        el.setAttribute("data-counted", "1");
        start();
        return;
      }
      const io = new IntersectionObserver(
        (entries) => {
          entries.forEach((e) => {
            if (e.isIntersecting) {
              el.setAttribute("data-counted", "1");
              io.unobserve(e.target);
              start();
            }
          });
        },
        { threshold: 0.4 }
      );
      io.observe(el);
    });
  }

  // ---------------------------------------------------------------
  // Header scroll state
  // ---------------------------------------------------------------
  function initHeader() {
    const h = document.querySelector(".site-header");
    if (!h) return;
    const onScroll = () => {
      if (window.scrollY > 12) h.classList.add("is-scrolled");
      else h.classList.remove("is-scrolled");
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // ---------------------------------------------------------------
  // Magnetic buttons
  // ---------------------------------------------------------------
  function initMagnetic() {
    if (reduced) return;
    document.querySelectorAll(".magnetic:not([data-mag])").forEach((el) => {
      el.setAttribute("data-mag", "1");
      el.addEventListener("mousemove", (e) => {
        const r = el.getBoundingClientRect();
        const x = e.clientX - r.left - r.width / 2;
        const y = e.clientY - r.top - r.height / 2;
        el.style.transform = `translate(${x * 0.12}px, ${y * 0.22}px)`;
      });
      el.addEventListener("mouseleave", () => {
        el.style.transform = "";
      });
    });
  }

  // ---------------------------------------------------------------
  // Cursor glow
  // ---------------------------------------------------------------
  function initCursor() {
    if (reduced || window.innerWidth < 900) return;
    if (document.querySelector(".cursor-glow")) return;
    const glow = document.createElement("div");
    glow.className = "cursor-glow";
    document.body.appendChild(glow);
    let tx = 0, ty = 0, cx = 0, cy = 0;
    document.addEventListener("mousemove", (e) => {
      tx = e.clientX;
      ty = e.clientY;
    });
    function loop() {
      cx += (tx - cx) * 0.12;
      cy += (ty - cy) * 0.12;
      glow.style.transform = `translate(${cx - 210}px, ${cy - 210}px)`;
      requestAnimationFrame(loop);
    }
    loop();
  }

  // ---------------------------------------------------------------
  // Stagger index
  // ---------------------------------------------------------------
  function initStagger() {
    document.querySelectorAll("[data-stagger]").forEach((parent) => {
      Array.from(parent.children).forEach((child, i) =>
        child.style.setProperty("--stagger-i", i)
      );
    });
  }

  // ---------------------------------------------------------------
  // Magnetic sticky scroll
  // Each [data-magnetic-scroll] section pins itself and parallaxes
  // its [data-parallax] children while pinned. The section releases
  // when its scroll budget is spent.
  // ---------------------------------------------------------------
  function initMagneticSticky() {
    if (reduced) return;
    const sections = document.querySelectorAll("[data-magnetic-scroll]");
    if (!sections.length) return;

    const state = new WeakMap();

    function measure(section) {
      const rect = section.getBoundingClientRect();
      const vh = window.innerHeight;
      // Budget = extra scroll the section pins for, in px
      const budget = parseFloat(section.dataset.magneticScroll) || vh * 0.6;
      state.set(section, {
        top: rect.top + window.scrollY,
        height: rect.height,
        budget,
      });
      // Make the wrapper tall enough so pinning has scroll room
      section.style.minHeight = `${rect.height + budget}px`;
      // Create inner pin node if not present
      let pin = section.querySelector(":scope > .magnetic-pin");
      if (!pin) {
        pin = document.createElement("div");
        pin.className = "magnetic-pin";
        // Move all current children into pin (once)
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
        const start = m.top - 80;           // start pin when section hits sticky top
        const end = m.top + m.budget - 80;  // release budget exhausted
        if (sy < start) {
          pin.style.transform = "";
          section.classList.remove("is-pinned");
          return;
        }
        if (sy > end) {
          pin.style.transform = "";
          section.classList.remove("is-pinned");
          return;
        }
        const p = (sy - start) / (end - start); // 0..1
        section.classList.add("is-pinned");
        pin.style.transform = `translate3d(0, ${(sy - start)}px, 0)`;
        // Parallax children
        section.querySelectorAll("[data-parallax]").forEach((child) => {
          const depth = parseFloat(child.dataset.parallax) || 0.2;
          child.style.transform = `translate3d(0, ${-p * depth * 120}px, 0)`;
        });
      });
    }

    let ticking = false;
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

  // ---------------------------------------------------------------
  // Scan-loop: run all inits, idempotent, safe on every DOM change
  // ---------------------------------------------------------------
  let pending = false;
  function refresh() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => {
      pending = false;
      initReveals();
      initCounters();
      initMagnetic();
      initStagger();
      initMagneticSticky();
    });
  }

  // After 1.5 s, force-reveal anything above the fold that still lacks the class.
// This catches late-hydrating pages where observers fired before layout settled.
  setTimeout(() => {
    const vh = window.innerHeight || 800;
    document.querySelectorAll(".reveal, .reveal-left, .reveal-scale").forEach((el) => {
      if (el.classList.contains("is-visible")) return;
      const r = el.getBoundingClientRect();
      if (r.top < vh && r.bottom > 0) {
        el.classList.add("is-visible");
      }
    });
  }, 1500);

  function init() {
    initHeader();
    initCursor();
    refresh();
  }

  if (document.readyState === "loading")
    document.addEventListener("DOMContentLoaded", init);
  else init();

  // Re-scan aggressively — NiceGUI swaps nodes on every mount & refresh.
  const mo = new MutationObserver(refresh);
  window.addEventListener("load", () => {
    mo.observe(document.body, { childList: true, subtree: true });
    refresh();
  });
  // Also re-scan shortly after load — some pages hydrate late
  setTimeout(refresh, 400);
  setTimeout(refresh, 1200);
})();