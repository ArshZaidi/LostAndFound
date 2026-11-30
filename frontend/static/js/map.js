/* Foundry — Leaflet campus map. Markers passed via window.__mapMarkers */
(function () {
  "use strict";

  window.initCampusMap = function (elId, markers, opts) {
    opts = opts || {};
    const el = document.getElementById(elId);
    if (!el || !window.L) return;
    if (el._leafletMap) return; // already initialised

    const center = opts.center || [28.545, 77.1926];
    const zoom = opts.zoom || 16;
    const map = L.map(el, { scrollWheelZoom: false }).setView(center, zoom);
    el._leafletMap = map;

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: "© OpenStreetMap",
    }).addTo(map);

    const green = "#075B45";
    const red = "#E65336";

    (markers || []).forEach((m) => {
      const isLost = m.kind === "lost";
      const color = isLost ? red : green;
      const icon = L.divIcon({
        className: "foundry-marker",
        html:
          `<span style="
            display:block;width:22px;height:22px;border-radius:50% 50% 50% 0;
            transform:rotate(-45deg);
            background:${color};border:3px solid #F5F0E6;
            box-shadow:0 4px 12px rgba(15,26,22,0.35);
          "></span>`,
        iconSize: [22, 22],
        iconAnchor: [11, 22],
      });
      const marker = L.marker(m.coordinates, { icon }).addTo(map);
      marker.bindPopup(
        `<div style="font-family:Oxanium,system-ui,sans-serif;min-width:200px;">
           <div style="font-size:10px;letter-spacing:0.14em;text-transform:uppercase;color:${color};font-weight:700;margin-bottom:6px;">${isLost ? "LOST" : "FOUND"}</div>
           <div style="font-size:14px;font-weight:700;color:#0F1A16;margin-bottom:6px;">${m.title}</div>
           <div style="font-size:12px;color:#6B726A;margin-bottom:10px;">${m.location || ""}</div>
           <a href="/item/${m.id}" style="display:inline-block;padding:6px 12px;background:${color};color:#F5F0E6;border-radius:6px;text-decoration:none;font-size:12px;font-weight:600;">View item</a>
         </div>`
      );
    });

    setTimeout(() => map.invalidateSize(), 200);
    return map;
  };

  // Wait for NiceGUI to mount the map div
  window.__foundryWaitForMap = function (elId, markers, opts) {
    let tries = 40;
    const tick = () => {
      const el = document.getElementById(elId);
      if (el) return window.initCampusMap(elId, markers, opts);
      if (--tries > 0) setTimeout(tick, 150);
    };
    tick();
  };
})();