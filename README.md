<p align="center">
  <h1 align="center">SocialPulse Studio</h1>
  <p align="center">
    <strong>Self-Hosted Multi-Account Social Media Command Center, Post Scheduler & Privacy-Isolated Workspace</strong>
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11+">
    <img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI">
    <img src="https://img.shields.io/badge/SQLite-WAL_Mode-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite WAL">
    <img src="https://img.shields.io/badge/Tests-25_Passing-brightgreen?style=flat-square" alt="25 Tests Passing">
    <img src="https://img.shields.io/badge/Security-Hardened-6C5CE7?style=flat-square&logo=shield&logoColor=white" alt="Security Hardened">
    <img src="https://img.shields.io/badge/100%25-Local_&_Private-7C3AED?style=flat-square" alt="100% Local & Private">
  </p>
</p>

---

Manage every social account from one dashboard. Compose posts with live previews, schedule them on a visual calendar, recycle evergreen content automatically — all running on your machine with zero cloud dependencies and full privacy isolation between accounts.

## Feature Highlights

| Feature | What It Does |
|---|---|
| **Privacy-Isolated Workspace** | Each account runs in its own Chrome/Edge sandbox (`--user-data-dir`) — zero cross-account cookie leakage, zero automation flags. One-click clipboard bridge to copy drafts into any platform window. |
| **Multi-Platform Composer** | Target multiple accounts per post. Live character counters and platform-specific previews for **X, Instagram, TikTok, LinkedIn, Facebook, YouTube, Threads, and Bluesky**. Drag-and-drop media uploads with chunked streaming (50 MB max). |
| **Visual Content Calendar** | Monday-start interactive month view. Color-coded status pills (draft, scheduled, published, failed, evergreen). Click any day to see or create posts. |
| **APScheduler Engine** | Background publisher checks every 30 seconds (`coalesce=True, max_instances=1`). Posts publish automatically at their scheduled time. SQLite WAL mode ensures zero lock contention. |
| **Evergreen Recycling** | Flag top-performing posts as evergreen. They auto-requeue on a custom day interval — your best content keeps working without manual rescheduling. |
| **Built-In Security Hardening** | Loopback-only binding (`127.0.0.1`), Fernet-encrypted credentials, path traversal protection, CSRF headers, chunked upload limits, strict CORS. See [Security](#security--privacy). |
| **About & Profile** | Editable workspace identity (display name, brand handle, bio, timezone, posting niche), live stats dashboard, and security overview — all persisted locally in SQLite. |

## Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                     127.0.0.1:1313                             │
│                                                                │
│  ┌──────────────┐    ┌───────────────────────────────────┐     │
│  │  React + Vite │    │  FastAPI Backend                   │     │
│  │  SPA Frontend │◄──►│                                    │     │
│  │               │    │  Routes:  accounts · posts ·       │     │
│  │  Dashboard    │    │          analytics · helpers ·     │     │
│  │  Workspace    │    │          profile · browser launch  │     │
│  │  Compose      │    │                                    │     │
│  │  Calendar     │    │  ┌───────────┐  ┌──────────────┐  │     │
│  │  Evergreen    │    │  │ SQLite DB │  │ APScheduler  │  │     │
│  │  Analytics    │    │  │ WAL Mode  │  │ 30s interval │  │     │
│  │  About        │    │  │ busy_tmout│  │ coalesce=T   │  │     │
│  └──────────────┘    │  └───────────┘  └──────────────┘  │     │
│                       └───────────────────────────────────┘     │
│                                   │                             │
│                      subprocess.Popen per account               │
│                 ┌──────────┐ ┌──────────┐ ┌──────────┐         │
│                 │ Chrome / │ │ Chrome / │ │ Chrome / │         │
│                 │ Edge     │ │ Edge     │ │ Edge     │         │
│                 │ Profile A│ │ Profile B│ │ Profile C│         │
│                 │          │ │          │ │          │         │
│                 │--user-   │ │--user-   │ │--user-   │         │
│                 │ data-dir │ │ data-dir │ │ data-dir │         │
│                 └──────────┘ └──────────┘ └──────────┘         │
└────────────────────────────────────────────────────────────────┘
```

Each browser window is a fully isolated Chrome/Edge instance (real installed browser — not Playwright's test build). Separate cookies, localStorage, cache, and login sessions per account. No `--enable-automation` flags, so platforms like Instagram see a genuine browser.

## Quick Start

**1. Clone & set up**

```bash
git clone https://github.com/Uwavo/social-pulse-studio.git
cd social-pulse-studio
python -m venv .venv
```

**2. Install dependencies**

```bash
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

**3. Launch**

```bash
python run.py
```

Open **http://localhost:1313** — everything runs locally on your machine.

## Security & Privacy

| Control | Detail |
|---|---|
| **Loopback binding** | Server bound to `127.0.0.1` — never exposed to LAN or Wi-Fi |
| **Encrypted credentials** | API keys stored with Fernet symmetric encryption (`0o600` file perms) |
| **Path traversal protection** | All file serving validates `realpath` stays within `frontend/dist/` |
| **Chunked upload limits** | Files streamed in 64 KB chunks; rejects >50 MB with HTTP 413 |
| **CSRF protection** | All state-changing endpoints require `X-Requested-With: XMLHttpRequest` |
| **Profile isolation** | Per-account `--user-data-dir` Chrome/Edge sandboxes — zero cookie leakage |
| **Strict CORS** | Only `http://localhost:1313` origin allowed |
| **No telemetry** | Zero cloud services, zero analytics, zero external calls unless you publish |
| **Data gitignored** | `./data/` holds DB, credentials, profiles, uploads — never committed |

## Project Structure

```
social-pulse-studio/
├── run.py                    # Entry point (uvicorn, h11, 127.0.0.1:1313)
├── requirements.txt
├── backend/
│   ├── app.py                # FastAPI app + lifespan + SPA serving
│   ├── database.py           # SQLite + WAL mode + async sessions
│   ├── models/               # SQLAlchemy models (Account, Post, Profile)
│   ├── routes/               # API endpoints (accounts, posts, profile, analytics, helpers)
│   ├── services/             # Scheduler, browser launcher, credentials, caption helper
│   └── adapters/             # Platform publish adapters (Bluesky, X, LinkedIn, Meta)
├── frontend/
│   └── src/                  # React SPA (Dashboard, Workspace, Compose, Calendar, About, etc.)
├── tests/                    # Unit, security, browser launch, and E2E tests
└── data/                     # [gitignored] DB, profiles, uploads, encrypted credentials
```

## Tests

```bash
python -m pytest tests/ -v
```

Covers accounts CRUD, post lifecycle, analytics, browser launcher isolation, security regression (SSRF, path traversal, upload limits, loopback binding), profile endpoints, and E2E smoke tests.

## License

MIT
