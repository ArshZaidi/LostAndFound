# Foundry — Campus Lost & Found (Frontend)

Premium, editorial Lost & Found experience for a campus, built entirely in
**Python + NiceGUI** with a custom CSS design system and minimal JS for
animation and Leaflet.

## Stack

- **Python 3.10+**, NiceGUI, httpx
- Custom CSS (`static/css/app.css`), no Tailwind
- Vanilla JS (`static/js/animations.js`, `static/js/map.js`)
- Leaflet + OpenStreetMap tiles for the campus map
- **LocalStorage** as the demo persistence layer (per-browser)

## Run

```bash
cd frontend
pip install -r requirements.txt
python main.py