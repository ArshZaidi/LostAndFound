/* Foundry — scroll reveals, counters, header, cursor glow, magnetic buttons */
(function () {
  "use strict";
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function initReveals() {
    const els = document.querySelectorAll(
      ".reveal:not(.is-visible), .reveal-left:not(.is-visible), .reveal-scale:not(.is-visible)"
    );
    if (!els.length) return;
    if (reduced || !("IntersectionObserver" in window)) {
      els.forEach((el) => el.classList.add("is-visible"));
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) {
            e.target.classList.add("is-visible");
            io.unobserve(e.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -8% 0px" }
    );
    els.forEach((el) => io.observe(el));
  }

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
          el.textContent = Math.floor(target * eased).toLocaleString() + suffix;
          if (p < 1) requestAnimationFrame(tick);
        }
        requestAnimationFrame(tick);
      };
      if (!("IntersectionObserver" in window)) { start(); return; }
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

  function initStagger() {
    document.querySelectorAll("[data-stagger]").forEach((parent) => {
      Array.from(parent.children).forEach((child, i) =>
        child.style.setProperty("--stagger-i", i)
      );
    });
  }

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
    });
  }

  function init() {
    initHeader();
    initCursor();
    refresh();
  }

  if (document.readyState === "loading")
    document.addEventListener("DOMContentLoaded", init);
  else init();

  // NiceGUI renders dynamically; watch for new nodes and re-scan.
  const mo = new MutationObserver(refresh);
  window.addEventListener("load", () => {
    mo.observe(document.body, { childList: true, subtree: true });
    refresh();
  });
})();