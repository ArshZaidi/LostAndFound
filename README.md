# Foundry — Campus Lost & Found

<p align="center">
  <strong>Every lost thing, found.</strong>
  <br />
  A smarter, safer, and more human way to reunite lost belongings with their owners.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/NiceGUI-Frontend-5898D4?style=for-the-badge" alt="NiceGUI" />
  <img src="https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV" />
  <img src="https://img.shields.io/badge/Status-In%20Development-orange?style=for-the-badge" alt="In Development" />
</p>

---

## The problem

Lost belongings are a surprisingly common problem on university campuses. A misplaced ID card, forgotten laptop charger, lost wallet, or set of keys can quickly turn into a frustrating search across group chats, notice boards, security offices, and word of mouth.

Existing approaches are fragmented. Information gets buried, descriptions are incomplete, and people often have to share personal contact details just to recover something they own.

**Foundry is built to make that process simpler.**

It brings lost-and-found reporting, searchable listings, visual and textual matching, recovery assistance, and a campus-oriented experience into one platform.

The idea is straightforward:

**Report it. Find a match. Verify it. Bring it home.**

## What is Foundry?

Foundry is a campus-focused Lost & Found platform designed around three principles:

- **Discoverability:** Make lost and found reports easier to search, browse, and compare.
- **Privacy:** Reduce unnecessary exposure of personal information during recovery.
- **Accountability:** Encourage careful ownership checks and responsible item handovers.

The platform combines a Python-based web interface with a separate FastAPI service for matching, image analysis, OCR-based demo checks, ticket generation, and recovery assistance.

## Features

### Finding and reporting

- Report lost belongings with relevant descriptions and details.
- Report found items to help owners identify their belongings.
- Browse recent listings and explore item categories.
- Search listings and narrow down results.
- View individual item details.
- Save listings for later reference.

### Intelligent matching

Foundry includes two complementary matching approaches.

**Text-based matching**

Compares lost and found item descriptions using a weighted similarity algorithm.

| Signal | Weight |
|---|---:|
| Description similarity | 35% |
| Category similarity | 30% |
| Shared tags | 25% |
| Location similarity | 10% |

The algorithm combines token overlap, Jaccard similarity, and sequence similarity to produce a score with an accompanying confidence band and explanatory signals.

**Photo-based matching**

Uses computer vision to compare two item photographs.

The current baseline combines:

- Colour histogram similarity.
- ORB keypoint matching.
- Mean colour similarity.

The resulting score helps identify visual similarities between photographs.

> Matching scores are suggestions, not proof of ownership. Differences in lighting, camera angle, image quality, and background can affect results.

### Verification assistance

Foundry includes an OCR-based demonstration workflow using Tesseract and Pytesseract.

It can inspect an uploaded image for general ID-card indicators, such as:

- Name fields.
- Identification-number fields.
- Expiry or validity indicators.
- Photo-related fields.
- Institutional keywords.

The service processes images in memory and does not return extracted personal ID numbers.

**Important:** This is a demonstration-level document check. It does not establish someone's identity, validate an institution's records, or prove ownership.

### Recovery tickets

Generate structured recovery tickets containing:

- A unique ticket reference.
- Lost or found incident classification.
- Item and location summary.
- Recommended next steps.
- Physical Lost & Found desk instructions.

The ticket workflow is deterministic and does not require an external AI provider.

### Recovery assistant

An assistant service can guide users through common recovery scenarios.

It supports a deterministic response mode by default and can optionally use an OpenAI-compatible language model when configured.

It can suggest actions such as:

- Comparing lost and found descriptions.
- Comparing item photographs.
- Generating a recovery ticket.
- Running a demonstration verification check.

### Campus experience

The frontend also includes:

- An interactive campus map using Leaflet and OpenStreetMap.
- Item categories and browsing views.
- Individual listing pages.
- Community and chat-oriented pages.
- A profile and saved-items experience.
- Reveal animations and custom interaction effects.
- Responsive layouts for different screen sizes.

---

## Design philosophy

Foundry uses a deliberately restrained visual identity rather than the typical generic dashboard aesthetic.

| Element | Direction |
|---|---|
| Primary background | Warm ivory |
| Primary accent | Deep emerald green |
| Secondary accent | Vermilion |
| Typography | Oxanium and Fraunces |
| Visual direction | Editorial, minimal, warm |
| Interaction | Smooth transitions and subtle motion |

The interface aims to feel approachable and considered, while keeping the actual recovery workflow clear and functional.

---

## Technology stack

### Frontend

| Technology | Purpose |
|---|---|
| Python | Application logic |
| NiceGUI | Web interface and page rendering |
| HTML / CSS | Custom interface and styling |
| JavaScript | Animations and browser interactions |
| Leaflet | Interactive maps |
| OpenStreetMap | Map tiles |
| LocalStorage | Demo persistence in the browser |
| HTTPX | Asynchronous backend communication |

### Backend

| Technology | Purpose |
|---|---|
| FastAPI | REST API framework |
| Pydantic | Request validation and response schemas |
| Pillow | Image processing |
| NumPy | Numerical operations |
| OpenCV | Computer vision and image comparison |
| Pytesseract | OCR integration |
| Tesseract OCR | OCR engine |
| HTTPX | Optional external LLM requests |
| Uvicorn | ASGI server |

---

## Architecture

Foundry separates the user-facing application from its processing services.

```text
                   ┌─────────────────────────┐
                   │        USER             │
                   │                         │
                   │  Browser / Mobile Web   │
                   └────────────┬────────────┘
                                │
                                ▼
                   ┌─────────────────────────┐
                   │       FRONTEND          │
                   │                         │
                   │       NiceGUI           │
                   │                         │
                   │  • Landing page         │
                   │  • Lost / Found reports │
                   │  • Listings             │
                   │  • Search               │
                   │  • Campus map           │
                   │  • Chat / Assistant     │
                   └────────────┬────────────┘
                                │
                    ┌───────────┴───────────┐
                    │                       │
                    ▼                       ▼
          ┌──────────────────┐   ┌────────────────────┐
          │    LocalStorage  │   │    FastAPI         │
          │                  │   │                    │
          │ Demo app data    │   │ REST API           │
          │ Saved items      │   │                    │
          │ Profiles         │   └─────────┬──────────┘
          │ Chats            │             │
          └──────────────────┘             ▼
                                ┌────────────────────┐
                                │  BACKEND SERVICES  │
                                │                    │
                                │  Text Matching     │
                                │  Photo Matching    │
                                │  OCR Verification  │
                                │  Ticket Generation │
                                │  AI Assistant      │
                                └────────────────────┘
```

### Important architecture note

The current frontend includes a browser-based LocalStorage persistence layer. This means demo listings, profiles, saved items, and other locally stored information are associated with the browser in which they were created.

The FastAPI backend is designed as a stateless processing service. It does not currently provide a shared database or persistent user-account system.

Consequently, the current implementation should be treated as a development/prototype architecture rather than a fully deployed multi-user campus platform.

---

## Project structure

```text
LostAndFound/
│
├── backend/
│   ├── main.py
│   ├── config.py
│   │
│   ├── routes/
│   │   ├── health.py
│   │   ├── matching.py
│   │   ├── verification.py
│   │   ├── tickets.py
│   │   └── assistant.py
│   │
│   ├── schemas/
│   │   ├── common.py
│   │   ├── matching.py
│   │   ├── ocr.py
│   │   ├── tickets.py
│   │   └── assistant.py
│   │
│   ├── services/
│   │   ├── text_matching.py
│   │   ├── photo_matching.py
│   │   ├── ocr_service.py
│   │   ├── ticket_service.py
│   │   └── assistant_service.py
│   │
│   └── utils/
│       ├── images.py
│       └── logging.py
│
├── frontend/
│   ├── main.py
│   ├── config.py
│   │
│   ├── components/
│   ├── pages/
│   ├── services/
│   ├── static/
│   │   ├── css/
│   │   │   └── app.css
│   │   ├── js/
│   │   │   ├── animations.js
│   │   │   └── map.js
│   │   └── ...
│   │
│   └── requirements.txt
│
├── requirements.txt
├── README.md
└── .gitignore
```

*The structure above highlights the principal application modules; individual files and assets may evolve as development continues.*

---

## Getting started

### Prerequisites

Make sure you have:

- Python 3.10 or newer.
- Git.
- pip.
- A modern web browser.

For OCR functionality, you will also need the Tesseract OCR system executable installed and accessible through your system PATH.

### 1. Clone the repository

```bash
git clone https://github.com/ArshZaidi/LostAndFound.git
cd LostAndFound
```

### 2. Set up the backend

Install the backend dependencies from the repository root:

```bash
python -m venv .venv
```

Activate the environment.

**Windows:**

```powershell
.venv\Scripts\activate
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

The backend will be available at:

- API root: `http://127.0.0.1:8000/`
- Health check: `http://127.0.0.1:8000/api/health`
- Interactive API documentation: `http://127.0.0.1:8000/docs`
- Alternative API documentation: `http://127.0.0.1:8000/redoc`

### 3. Set up the frontend

Open a second terminal.

Activate the same virtual environment, then:

```bash
cd frontend
pip install -r requirements.txt
python main.py
```

Open:

```text
http://localhost:8080
```

The frontend is configured to communicate with the backend at:

```text
http://localhost:8000
```

Both services should be running for backend-powered functionality.

---

## Environment configuration

The backend uses environment-based configuration through Pydantic Settings.

Create a `.env` file in the repository root if you need to customise the defaults.

```env
APP_NAME=Campus Lost & Found API
APP_VERSION=1.0.0
API_PREFIX=/api

CORS_ORIGINS=http://localhost:8080,http://127.0.0.1:8080

MAX_IMAGE_BYTES=8388608
OCR_ENABLED=true
OCR_LANGUAGE=eng

LOG_LEVEL=INFO
```

### Optional language model configuration

The assistant can use an OpenAI-compatible chat-completions API when credentials and a model are configured.

```env
LLM_PROVIDER=openai
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=your_model_name
LLM_TIMEOUT_SECONDS=10
```

These settings are optional. Without them, the assistant falls back to its deterministic response engine.

**Never commit API keys, credentials, or private environment files to GitHub.**

---

## API reference

The backend exposes the following routes under `/api`.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Service status and feature availability |
| POST | `/matching/text` | Compare lost and found item descriptions |
| POST | `/matching/photo` | Compare two item photographs |
| POST | `/verification/ocr` | Run a demonstration OCR check |
| POST | `/tickets/generate` | Generate a recovery ticket |
| POST | `/assistant/respond` | Obtain recovery assistance |

### Text matching

`POST /api/matching/text`

Example request:

```json
{
  "lost_item": {
    "description": "Black Casio digital watch with a navy blue strap",
    "category": "electronics",
    "tags": ["casio", "watch", "black", "navy"],
    "location": "Sports Complex"
  },
  "found_item": {
    "description": "Dark digital wristwatch found near the sports ground",
    "category": "electronics",
    "tags": ["watch", "digital", "black"],
    "location": "Sports Complex"
  },
  "max_candidates": 1
}
```

The response includes:

- Similarity score.
- Confidence classification.
- Matching reasons.
- Weighted signal breakdown.
- Matching method.

### Photo matching

`POST /api/matching/photo`

Send two image files as `multipart/form-data`:

```text
image_a: lost_item.jpg
image_b: found_item.jpg
```

The response contains a similarity score, confidence band, component scores, reasons, and limitations.

### OCR verification

`POST /api/verification/ocr`

Send one image as `multipart/form-data`:

```text
image: student_id.jpg
```

The response contains available OCR signals and explanatory notes. It does not return extracted identity information.

### Ticket generation

`POST /api/tickets/generate`

Example request:

```json
{
  "item_name": "Black Casio Watch",
  "incident_type": "lost",
  "approximate_date": "2026-11-28",
  "campus_location": "Sports Complex",
  "description": "Black digital watch with a navy strap."
}
```

### Assistant

`POST /api/assistant/respond`

Example request:

```json
{
  "message": "I lost my student ID near the cafeteria.",
  "context": "The item was last seen around lunchtime."
}
```

For complete request schemas and response examples, run the backend and visit `/docs`.

---

## Privacy and responsible use

Foundry is designed with privacy-conscious recovery workflows in mind.

Current backend safeguards include:

- Image upload validation and size limits.
- In-memory image processing.
- No persistent storage of uploaded ID images by the OCR service.
- No return of raw OCR-extracted ID numbers.
- Environment-based configuration for optional API credentials.
- Explicit limitations on automated matching and verification.

However, these safeguards do not make the application production-secure by themselves.

Before a real campus deployment, the platform needs a complete authentication and authorization system, secure shared persistence, protected image storage, rate limiting, abuse prevention, and a properly reviewed data-retention policy.

**A similarity score is not ownership verification. An OCR result is not identity verification. Final handovers should use independent proof of ownership and an accountable campus process.**

---

## Current development status

Foundry is an actively developed project. Its frontend, backend services, and interface are evolving independently.

| Area | Current implementation |
|---|---|
| NiceGUI frontend | Implemented |
| Custom design system | Implemented |
| Lost / found reporting pages | Present |
| Listings and item browsing | Present |
| Browser-based demo persistence | Implemented |
| FastAPI service | Implemented |
| Text similarity engine | Implemented |
| OpenCV photo comparison | Implemented |
| OCR demonstration service | Implemented |
| Recovery ticket generation | Implemented |
| Deterministic assistant | Implemented |
| Optional LLM integration | Supported by backend configuration |
| Shared database | Not currently implemented |
| Production authentication | Not currently implemented |
| Production multi-user persistence | Not currently implemented |

*Note: A backend endpoint existing does not automatically mean every frontend interaction is fully integrated with it. Frontend-to-backend payloads and upload formats should be tested together before treating a workflow as complete.*

---

## Roadmap

The longer-term direction for Foundry includes:

- [ ] Shared PostgreSQL database for campus-wide listings.
- [ ] Secure student authentication and campus email verification.
- [ ] Persistent user profiles and recovery history.
- [ ] Secure image storage and controlled access.
- [ ] End-to-end integration of frontend and backend workflows.
- [ ] Improved semantic and visual item matching.
- [ ] Real-time notifications for potential matches.
- [ ] Verified handover and claim-management workflows.
- [ ] Administrative dashboard for campus Lost & Found teams.
- [ ] Deployment-ready monitoring, logging, and security controls.

---

## Contributing

Contributions, suggestions, bug reports, and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Test the affected frontend or backend functionality.
5. Submit a pull request with a clear description of the changes.

Example:

```bash
git checkout -b feature/your-feature
git add .
git commit -m "Add: your feature"
git push origin feature/your-feature
```

For bugs and suggestions, open a GitHub Issue with steps to reproduce the problem and relevant screenshots or logs.

---

## The idea behind Foundry

A lost item is rarely just an object.

It might be someone's college ID, a set of keys they need to get home, a notebook full of work, or something with personal value that cannot simply be replaced.

Finding it should not require searching through hundreds of messages or exposing personal information to strangers.

**Foundry exists to make returning something lost feel as straightforward as finding it.**

---

<p align="center">
  <strong>FOUNDRY</strong>
  <br />
  Every lost thing, found.
  <br /><br />
  Built for campuses. Designed for people.
</p>

<p align="center">
  <a href="https://github.com/ArshZaidi/LostAndFound">GitHub Repository</a>
</p>
