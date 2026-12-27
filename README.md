<p align="center">
  <h1 align="center">SocialPulse Studio</h1>
  <p align="center">
    <strong>Self-Hosted Multi-Account Social Media Command Center, Post Scheduler & Privacy-Isolated Workspace</strong>
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11+">
    <img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI">
    <img src="https://img.shields.io/badge/SQLite-WAL_Mode-003B57?style=flat-square&logo=sqlite&logoColor=white" alt="SQLite WAL">
    <img src="https://img.shields.io/badge/Tests-21_Passing-brightgreen?style=flat-square" alt="21 Tests Passing">
    <img src="https://img.shields.io/badge/100%25-Local_&_Private-7C3AED?style=flat-square" alt="100% Local & Private">
    <img src="https://img.shields.io/badge/License-MIT-yellow?style=flat-square" alt="MIT License">
  </p>
</p>

---

Manage every social account from one dashboard. Compose posts with live previews, schedule them on a visual calendar, recycle evergreen content automatically — all running on your machine with zero cloud dependencies and full privacy isolation between accounts.

## Feature Highlights

| Feature | What It Does |
|---|---|
| **Privacy-Isolated Workspace** | Each account runs in its own Chromium sandbox (`--user-data-dir`) with DNS-level tracker blocking. Zero cross-account cookie leakage. One-click clipboard bridge to copy drafts into any platform window. |
| **Multi-Platform Composer** | Target multiple accounts per post. Live character counters and platform-specific previews for **X, Instagram, TikTok, LinkedIn, Facebook, YouTube, Threads, and Bluesky**. Drag-and-drop media uploads. |
| **Visual Content Calendar** | Monday-start interactive month view. Color-coded status pills (draft, scheduled, published, failed, evergreen). Click any day to see or create posts. |
| **Background Scheduler** | APScheduler checks every 30 seconds. Posts publish automatically at their scheduled time via platform API adapters. SQLite WAL mode ensures zero lock contention. |
| **Evergreen Recycling** | Flag top-performing posts as evergreen. They auto-requeue on a custom day interval after publishing — your best content keeps working. |
| **Analytics & Export** | Posting streak tracker, status breakdowns, activity feed. One-click CSV export (`utf-8-sig` for Excel compatibility). |
| **API + Browser Modes** | Connect accounts via API credentials (encrypted at rest with Fernet) or use the isolated browser workspace for platforms without API access. |

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   localhost:1313                         │
│  ┌──────────────┐    ┌──────────────────────────────┐   │
│  │  React + Vite │    │  FastAPI Backend              │   │
│  │  SPA Frontend │◄──►│  Routes: accounts, posts,     │   │
│  │  (dashboard,  │    │  analytics, helpers, launch   │   │
│  │   composer,   │    │                               │   │
│  │   calendar)   │    │  ┌─────────┐  ┌───────────┐  │   │
│  └──────────────┘    │  │SQLite DB│  │APScheduler│  │   │
│                       │  │WAL Mode │  │  (30s)    │  │   │
│                       │  └─────────┘  └───────────┘  │   │
│                       └──────────────────────────────┘   │
│                                 │                        │
│                    subprocess.Popen per account           │
│               ┌─────────┐ ┌─────────┐ ┌─────────┐       │
│               │Chromium │ │Chromium │ │Chromium │       │
│               │Profile A│ │Profile B│ │Profile C│       │
│               │--user-  │ │--user-  │ │--user-  │       │
│               │data-dir │ │data-dir │ │data-dir │       │
│               │+DNS     │ │+DNS     │ │+DNS     │       │
│               │blocking │ │blocking │ │blocking │       │
│               └─────────┘ └─────────┘ └─────────┘       │
└─────────────────────────────────────────────────────────┘
```

Each browser window is a fully isolated Chromium instance — separate cookies, localStorage, cache, and login sessions. Tracker domains (Google Analytics, DoubleClick, Hotjar, Mixpanel, etc.) are blocked at the DNS level via `--host-resolver-rules`.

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
python -m playwright install chromium
```

**3. Launch**

```bash
python run.py
```

Open **http://localhost:1313** — everything runs locally.

## Security & Privacy

- **100% local** — no cloud services, no telemetry, no external calls unless you publish a post
- **Data directory gitignored** — `./data/` holds your database, encrypted credentials, browser profiles, and uploads; never committed
- **CSRF protection** — all state-changing endpoints require `X-Requested-With: XMLHttpRequest`
- **Encrypted credentials** — API keys stored with Fernet symmetric encryption in `./data/accounts.json` (file permissions `0o600`)
- **Media upload allowlist** — only `.jpg`, `.jpeg`, `.png`, `.webp`, `.gif`, `.mp4` accepted
- **DNS tracker blocking** — each browser window blocks analytics/ad trackers at the network level
- **Strict CORS** — only `http://localhost:1313` origin allowed

## Project Structure

```
social-pulse-studio/
├── run.py                    # Entry point (uvicorn, h11, port 1313)
├── requirements.txt
├── backend/
│   ├── app.py                # FastAPI app + lifespan
│   ├── database.py           # SQLite + WAL mode + async sessions
│   ├── models/               # SQLAlchemy models (Account, Post)
│   ├── routes/               # API endpoints
│   ├── services/             # Scheduler, browser launcher, credentials
│   └── adapters/             # Platform publish adapters (Bluesky, X, LinkedIn, Meta)
├── frontend/
│   └── src/                  # React SPA (Dashboard, Workspace, Compose, Calendar, etc.)
├── tests/                    # 21 tests: unit, browser launch, E2E smoke
└── data/                     # [gitignored] DB, profiles, uploads, credentials
```

## Tests

```bash
python -m pytest tests/ -v
```

21 tests covering accounts CRUD, post lifecycle, analytics, browser launcher isolation, and a full Playwright E2E smoke test that starts the server, navigates every tab, and creates an account.

## License

MIT
