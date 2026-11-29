# KSL Cards

An offline-capable Kenyan Sign Language (KSL) learning platform for Deaf and hard-of-hearing (D/HoH) learners in Kakuma Refugee Camp, Kenya.

BSc Software Engineering mission capstone, African Leadership University.
**Author:** Abraham Herjok Mach · **Supervisor:** Pelin Mutanguha

|              |                                                                                                          |
| ------------ | -------------------------------------------------------------------------------------------------------- |
| Live app     | <https://ksl-cards.vercel.app>                                                                           |
| API          | <https://ksl-cards-production.up.railway.app> (endpoints under `/api/`)                                  |
| Admin panel  | <https://ksl-cards-production.up.railway.app/admin/>                                                     |
| Source code  | <https://github.com/erjok2020/ksl-cards>                                                                 |
| Demo video   | [Final product demo](https://drive.google.com/file/d/1oWAMM8Xcbt90h6e1_e1Q9cZFyelaSstd/view?usp=sharing) |
| Report (PDF) | <!-- TODO: path in repo or link -->                                                                      |

> **Content notice:** the 18 starter signs are generated placeholder clips that show the English word on screen. They are **not KSL signs** and have not been reviewed by Deaf KSL users. The app labels them "Sample clips: not yet reviewed". Replace them with recordings approved by a Deaf KSL reviewer before the app is used for teaching.

---

## Contents

- [What it does](#what-it-does)
- [Architecture](#architecture)
- [Repository layout](#repository-layout)
- [Quick start with Docker (recommended)](#quick-start-with-docker-recommended)
- [Manual setup (without Docker)](#manual-setup-without-docker)
- [Environment variables](#environment-variables)
- [Demo accounts and roles](#demo-accounts-and-roles)
- [Running the tests](#running-the-tests)
- [Testing offline mode](#testing-offline-mode)
- [Adding sign videos](#adding-sign-videos)
- [Storage](#storage)
- [API overview](#api-overview)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)
- [Limitations and next steps](#limitations-and-next-steps)
- [Licence and acknowledgements](#licence-and-acknowledgements)

---

## What it does

Each card shows a short KSL sign video with replay and 0.5× / 0.75× / 1× speed controls, the English word, a context sentence and a written description of the movement. Lessons are grouped into modules (Greetings, Numbers, Family), and each lesson ends with a short lesson check.

Every account has one role. Roles are kept separate so the person who films a sign never approves it.

| Role                                   | Can do                                                                                                                                                                             |
| -------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Learner** (default for new accounts) | Browse modules, watch signs, take lesson checks (no timer, pass mark 75%), track progress, download modules for offline use                                                        |
| **Teacher**                            | Everything a learner can, plus create lessons and upload sign videos (MP4, WebM or iPhone MOV, up to 25 MB). The server compresses each upload. Uploads stay hidden until approved |
| **Deaf KSL reviewer**                  | Approve, request a re-recording or reject an upload, with notes. Cannot review their own uploads                                                                                   |
| **Administrator**                      | Manage users and roles, reset passwords, upload content, edit the FAQ and policy pages in the Django admin. Accounts made with `createsuperuser` are administrators                |

Every review decision is stored as a `SignReview`, giving an audit trail of who approved what and when. Only approved signs are shown to learners. The FAQ, privacy policy and feedback pages work without signing in. Feedback is anonymous unless the sender opts in.

**Passwords.** The app stores no email address or phone number, so there is no reset link. Signed-in users change their password from **Account**. If someone forgets theirs, an administrator opens **Manage content → Users & roles → Reset password**, and the app shows a temporary password once. The administrator gives it to the user in person, and the user must choose a new password at their next sign-in.

### How offline works

- **App shell:** the service worker caches the app on first visit, so it opens with no connection.
- **Lesson text:** fetched fresh when online, served from the last saved copy when offline.
- **Videos:** saved only when a learner downloads a module, because video files are large. The module's download size is shown before downloading. The **Downloads** page shows storage used, warns when the device is low on space, and lets the learner remove a module. The app asks the browser to keep downloaded files (best effort).
- **Progress and lesson-check results:** each update is stored on the device (IndexedDB) with a unique `client_event_id`, then sent to the server when the connection returns. The server ignores ids it has already seen, so re-sending never creates duplicates, and it re-scores every lesson-check answer.
- **Sign-in:** JWT. Downloaded content needs no token. When a learner comes back online, an expired access token is refreshed automatically. Refresh tokens last 30 days.

---

## Architecture

```text
React 19 + TypeScript PWA (Vite, Tailwind CSS, Workbox service worker, IndexedDB)
        │  HTTPS / JSON (JWT auth)
        ▼
Django 6 + Django REST Framework API  ──►  FFmpeg (compresses uploaded videos)
        │
        ▼
MySQL 8.4 (SQLite for local development)     Media files on the server's disk
```

**Hosting:** the frontend is on Vercel. The API (built from `backend/Dockerfile`) and MySQL run on Railway.

**Docker Compose:** nginx serves the PWA and forwards `/api`, `/admin`, `/static` and `/media` to the API, so the app and the API share one address.

---

## Repository layout

```text
ksl-cards/
├── backend/
│   ├── api/                     Models, views, permissions, video compression, tests
│   │   └── management/commands/ seed_lessons, seed_content
│   ├── ksl_backend/             Django settings and URLs
│   ├── media/samples/           Placeholder clips used by seed_lessons
│   ├── templates/
│   ├── Dockerfile, docker-entrypoint.sh
│   ├── requirements.txt
│   └── .env.example             Backend variables (reference)
├── frontend/
│   ├── src/                     pages/, components/, lib/ (API, downloads, progress), sw/ (service worker)
│   ├── public/
│   ├── Dockerfile, nginx.conf
│   ├── vercel.json
│   └── .env.development, .env.production
├── docker-compose.yml           MySQL + API (gunicorn) + frontend (nginx)
└── Readme.md
```

---

## Quick start with Docker (recommended)

**Requirements:** Docker Desktop (includes Docker Compose) and Git.

```bash
git clone https://github.com/erjok2020/ksl-cards.git
cd ksl-cards
docker compose up --build
```

Then open:

- App: <http://localhost:8080>
- API: <http://localhost:8080/api/> (for example <http://localhost:8080/api/faq/>)
- Admin panel: <http://localhost:8080/admin/>

Each time it starts, the API waits for MySQL and applies migrations. On the first start it also loads the starter content once: FAQ, draft privacy policy, and 3 modules with 18 placeholder signs.

Create an administrator:

```bash
docker compose exec backend python manage.py createsuperuser
```

Stop with `Ctrl+C`. `docker compose down -v` also deletes the database and uploaded videos.

The defaults work for local use. For anything else, create a `.env` file next to `docker-compose.yml`:

```bash
DJANGO_SECRET_KEY=a-long-random-string
MYSQL_PASSWORD=choose-a-password
MYSQL_ROOT_PASSWORD=choose-another-password
SEED_SAMPLE_LESSONS=false   # once reviewed recordings are uploaded
```

---

## Manual setup (without Docker)

**Requirements:**

- Python 3.12+
- Node.js 22
- Git

**Optional:**

- **FFmpeg** compresses uploads. Check with `ffmpeg -version`. Without it, MP4 and WebM files are stored as uploaded and MOV files are refused.
- **MySQL 8.** Local development uses SQLite by default, so you only need MySQL if you want it locally.

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_lessons      # 3 modules, 18 placeholder signs
python manage.py seed_content      # FAQ and draft privacy policy (never overwrites edits)
python manage.py createsuperuser   # becomes an Administrator
DJANGO_DEBUG=true python manage.py runserver
```

The API runs at <http://127.0.0.1:8000>. On Windows, set the variable first: `set DJANGO_DEBUG=true` (cmd) or `$env:DJANGO_DEBUG="true"` (PowerShell).

**Using MySQL locally.** The settings read environment variables only, not a `.env` file. Create the database and export the variables (listed in `backend/.env.example`) before running `migrate`:

```bash
mysql -u root -p -e "CREATE DATABASE ksl_cards CHARACTER SET utf8mb4;"
export DJANGO_DB_ENGINE=mysql DJANGO_DB_NAME=ksl_cards DJANGO_DB_USER=root \
       DJANGO_DB_PASSWORD=your-password DJANGO_DB_HOST=127.0.0.1 DJANGO_DB_PORT=3306
python manage.py migrate
```

### Frontend

```bash
cd frontend
npm install
npm run dev                        # http://localhost:5173
```

The dev server reads `frontend/.env.development`, which already points at `http://127.0.0.1:8000`. The service worker also runs in dev mode.

---

## Environment variables

**Backend.** These are read from the environment. `settings.py` does not load `.env` files.

| Variable                                                     | Default                                             | Purpose                                                                       |
| ------------------------------------------------------------ | --------------------------------------------------- | ----------------------------------------------------------------------------- |
| `DJANGO_SECRET_KEY`                                          | insecure development key                            | Set a long random string in production                                        |
| `DJANGO_DEBUG`                                               | `False`                                             | `true` for local development only                                             |
| `DJANGO_ALLOWED_HOSTS`                                       | `localhost,127.0.0.1,[::1]`                         | Comma-separated hostnames the API answers to                                  |
| `DJANGO_DB_ENGINE`                                           | `sqlite3`                                           | `sqlite3` or `mysql`                                                          |
| `DJANGO_DB_NAME` / `_USER` / `_PASSWORD` / `_HOST` / `_PORT` | `ksl_cards` / `root` / empty / `127.0.0.1` / `3306` | MySQL connection, used when the engine is `mysql`                             |
| `DJANGO_MEDIA_ROOT`                                          | `backend/media`                                     | Where uploaded videos and posters are stored                                  |
| `JWT_ACCESS_MINUTES`                                         | `60`                                                | Access token lifetime                                                         |
| `JWT_REFRESH_DAYS`                                           | `30`                                                | Refresh token lifetime                                                        |
| `SEED_SAMPLE_LESSONS`                                        | `true`                                              | Docker only. `false` stops the placeholder modules being added on first start |

**Docker Compose only** (root `.env`): `MYSQL_PASSWORD` and `MYSQL_ROOT_PASSWORD`. Compose passes `MYSQL_PASSWORD` to the API as `DJANGO_DB_PASSWORD`.

**Frontend** (set at build time):

| Variable       | Example                 | Purpose                                                                                  |
| -------------- | ----------------------- | ---------------------------------------------------------------------------------------- |
| `VITE_API_URL` | `http://127.0.0.1:8000` | API address, without `/api`. Empty means the same address as the page (the Docker setup) |

`.env` files are listed in `.gitignore`. Never commit one.

---

## Demo accounts and roles

New registrations are learners. To try the other roles, sign in as the superuser and change a user's role under **Manage content → Users & roles**, or in `/admin/`.

<!-- Optional: list demo accounts for the panel here, with passwords shared privately, not in the repo. -->

---

## Running the tests

Backend (71 tests):

```bash
cd backend && python manage.py test api

# Inside Docker (runs against SQLite in the container)
docker compose exec -e DJANGO_DB_ENGINE=sqlite3 backend python manage.py test api
```

The two video-compression tests are skipped when FFmpeg is not installed. The Docker image includes FFmpeg.

Frontend:

```bash
cd frontend
npm run typecheck
npm run lint
npm run build                      # type check + production bundle
```

---

## Testing offline mode

1. Open the live site (or a local production build, below) in Chrome and sign in.
2. Open a module and download it. Its size is shown first.
3. In DevTools, go to **Network** and set **Offline**.
4. Reload. The header shows **Offline: using saved lessons**. Downloaded lessons, videos and lesson checks still work.
5. Complete a lesson or a lesson check, then set the network back to online. Progress syncs automatically. Check the **Progress** page.

**Local production build:** `npm run build` uses `frontend/.env.production`, which points at the live Railway API. To test against your local API instead:

```bash
cd frontend
VITE_API_URL=http://127.0.0.1:8000 npm run build
npm run preview                    # http://localhost:4173
```

---

## Adding sign videos

Sign in as a teacher or administrator and open **Manage content → Upload signs**. Videos can be MP4, WebM or MOV, up to 25 MB, with an optional poster image (JPEG, PNG or WebP).

- The server re-encodes each video with FFmpeg to an H.264 MP4: at most 720 px tall, no audio, and able to start playing before it has fully downloaded. Only the compressed copy is stored. If compression doesn't make the file smaller, the original MP4 or WebM is kept.
- New uploads enter the **Review queue** as pending. Nothing is visible to learners until a Deaf KSL reviewer approves it.
- Replacing a video or editing a card's text sends the sign back for review.

---

## Storage

- **Server:** uploads are stored under `DJANGO_MEDIA_ROOT` (`signs/` and `posters/`). In Docker these are named volumes, so they survive restarts. Each card's file size is recorded and shown in the Django admin card list. It is also used for each module's download size.
- **Learner's device:** modules are downloaded one at a time. The **Downloads** page shows storage used, warns when free space is low (under 50 MB free, or over 90% of the browser's allowance used), and lets the learner remove a module.

---

## API overview

| Endpoint                                                    | Who            | What                                                             |
| ----------------------------------------------------------- | -------------- | ---------------------------------------------------------------- |
| `POST /api/register/`, `POST /api/login/`                   | anyone         | Returns `access`, `refresh` and the user with role               |
| `POST /api/token/refresh/`                                  | anyone         | New access token                                                 |
| `GET /api/me/`                                              | signed in      | Current user                                                     |
| `POST /api/password/change/`                                | signed in      | Change your own password                                         |
| `GET /api/lessons/`                                         | signed in      | Lessons with approved signs, module, card count, download size   |
| `GET /api/lessons/<id>/cards/`                              | signed in      | Approved cards only                                              |
| `POST /api/progress/sync/`                                  | signed in      | Batch of progress events, de-duplicated by `client_event_id`     |
| `GET /api/progress/me/`                                     | signed in      | Your progress                                                    |
| `GET /api/quiz-attempts/`, `POST /api/quiz-attempts/sync/`  | signed in      | Your lesson-check results                                        |
| `GET/POST /api/manage/lessons/`                             | teacher, admin | List or create lessons                                           |
| `GET/POST /api/manage/cards/`                               | teacher, admin | List or upload signs                                             |
| `PATCH/DELETE /api/manage/cards/<id>/`                      | teacher, admin | Replace a video or fix text (sends it back to review), or delete |
| `GET /api/reviews/pending/`, `POST /api/cards/<id>/review/` | reviewer       | Review queue and decisions                                       |
| `GET /api/users/`, `PATCH /api/users/<id>/`                 | admin          | Users and roles                                                  |
| `POST /api/users/<id>/reset-password/`                      | admin          | Set a temporary password                                         |
| `GET /api/faq/`, `GET /api/pages/<slug>/`                   | anyone         | FAQ entries and policy pages                                     |
| `POST /api/feedback/`                                       | anyone         | Feedback, limited to 5 per hour                                  |
| `GET /media/...`                                            | anyone         | Sign videos and posters (supports Range requests)                |

---

## Deployment

- **Frontend (Vercel):**
  - Root directory `frontend`, build command `npm run build`, output directory `dist`.
  - `VITE_API_URL` comes from `frontend/.env.production`. Override it in Vercel's environment settings if the API moves.
  - `vercel.json` sends every route to `index.html` and stops `sw.js` from being cached.
  - Vercel redeploys on every push to `main`.
- **Backend (Railway):**
  - Deploy `backend/` with its Dockerfile and add a MySQL service.
  - Set `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS` (including the Railway domain), `DJANGO_DB_ENGINE=mysql`, and the `DJANGO_DB_*` values from the MySQL service.
  - Each start applies migrations, and the first start adds the starter content.
- **Offline school server (no internet):**

  1. Run `docker compose up` on one laptop.
  2. Add the laptop's local IP address to `DJANGO_ALLOWED_HOSTS` in `.env`.
  3. Connect the other devices to the same Wi-Fi or hotspot and open `http://<laptop-ip>:8080`.

  Browsers only allow service workers and offline downloads over HTTPS or on `localhost`. In this setup, learners therefore stream lessons from the laptop while connected to it instead of downloading modules.

---

## Troubleshooting

| Problem                                                                            | Fix                                                                                                                      |
| ---------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| `mysqlclient` fails to install (it's in `requirements.txt` even when using SQLite) | macOS: `brew install mysql pkg-config`. Ubuntu: `sudo apt install default-libmysqlclient-dev pkg-config build-essential` |
| MOV upload refused: "This video could not be converted"                            | FFmpeg is missing. Install it, or use Docker                                                                             |
| A local `npm run preview` shows live data                                          | The build used `.env.production`. Rebuild with `VITE_API_URL=http://127.0.0.1:8000 npm run build`                        |
| "Bad Request (400)" when opening the app from another device                       | Add that hostname or IP address to `DJANGO_ALLOWED_HOSTS`                                                                |
| Port 8080 already in use                                                           | Change `"8080:80"` in `docker-compose.yml`, for example to `"8081:80"`                                                   |

---

## Limitations and next steps

- **Real, reviewed content:** the review workflow is in place, but the placeholder clips still need to be replaced with signs recorded and approved by Deaf KSL users. Partnering with KSL experts or the Kenya National Association of the Deaf is the next step.
- **Sign variants:** each card holds one sign. KSL varies by region, so supporting several variants per concept is the next change to the data model.
- **More content:** more modules and lessons, chosen with Deaf stakeholders.

---

## Licence and acknowledgements

<!-- TODO: choose a licence (e.g. MIT) and add a LICENSE file. There is none in the repo yet. -->

Sign recordings added to the platform are used with the signers' written consent and are not covered by the code licence.

Thanks to Pelin Mutanguha (supervisor) and the ALU defense panel.
