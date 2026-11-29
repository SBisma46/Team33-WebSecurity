# Build, Break & Secure — Web Security Lab (Flask + SQLite)

Three local apps:

| Folder | What it is | Port |
|---|---|---|
| `vulnerable_app/` | Login portal with five deliberate flaws (V1–V5) | 127.0.0.1:5000 |
| `fixed_app/` | The same portal with all five flaws fixed | 127.0.0.1:5002 |
| `pentest_tool/` | Dashboard that tests both portals and records evidence | 127.0.0.1:5001 |

Everything runs on localhost only. All accounts and data are fictional.

## Setup

Needs Python 3.10+ (Windows PowerShell commands shown; use `py` if `python` isn't found).

```powershell
python -m pip install -r requirements.txt
```

## Reset the database

Each portal has its own `users.db`. `seed.py` deletes and recreates it, so run it any time data looks wrong.

```powershell
python vulnerable_app/seed.py     # plaintext passwords
python fixed_app/seed.py          # hashed passwords
```

## Run

All three run at the same time, each in its own terminal.

```powershell
# Terminal 1 — vulnerable portal (before fix)   http://127.0.0.1:5000
python vulnerable_app/seed.py
python vulnerable_app/app.py

# Terminal 2 — fixed portal (after fix)          http://127.0.0.1:5002
python fixed_app/seed.py
python fixed_app/app.py

# Terminal 3 — testing tool                      http://127.0.0.1:5001
python pentest_tool/app.py
```

In the tool, pick the portal with the **Vulnerable portal / Fixed portal** switch in the header, then use **Run All** or **Run Test** on a card. **Verify Both (Before → After)** runs every check on the vulnerable portal, then on the fixed one, and opens the report with the results side by side.

Each portal uses its own session cookie (`vuln_session`, `fixed_session`), so one browser can stay logged into both.

The footer of every portal page says `BUILD: VULNERABLE` or `BUILD: FIXED`; the tool reads it to label each run.

## Login credentials (dummy accounts)

Created by `seed.py`, the same on both builds. Log in at http://127.0.0.1:5000/login (vulnerable) or http://127.0.0.1:5002/login (fixed).

| ID | Username | Password | Role | Display name | Email |
|---|---|---|---|---|---|
| 1 | `alisha` | `alisha123` | admin | Admin Alisha | alisha@lab.local |
| 4 | `bisma` | `bisma123` | admin | Admin Bisma | bisma@lab.local |
| 2 | `alice` | `alice123` | user | Alice Khan | alice@lab.local |
| 3 | `bob` | `bob123` | user | Bob Raza | bob@lab.local |

- **Admins** (alisha, bisma) land on the Admin console after login and can open the Dashboard, every profile and Search.
- **Users** (alice, bob) land on the Dashboard (with their own profile) and can open Search. The sidebar hides the admin links from them; on the fixed build, /admin and other people's profiles show `ACCESS_DENIED`.
- Usernames and passwords are case-sensitive. The testing tool needs no login.

Full step-by-step test sheet: `docs/CREDENTIALS.md`.

> **Note for judges: accounts differ slightly from the brief.** The brief describes 1 admin and shows V1 as `admin' --`. This portal has two admins (`alisha`, `bisma`) and no account named `admin`, so the V1 input is **`alisha' --`** (or `bisma' --`, or `' OR 1=1 --`, which logs in as the first user, alisha). The literal `admin' --` is rejected even on the vulnerable build because that username does not exist. The flaw, the route and the fix are exactly as the brief describes.

## Vulnerabilities and lab inputs

| ID | Flaw | Route | Lab input | Where it lives | Fix |
|---|---|---|---|---|---|
| V1 | SQL injection | POST /login | username `alisha' --`, any password | `auth.verify_login()` | Parameterized query + `check_password_hash` |
| V2 | Authentication bypass | POST /quick-login | alice with empty or wrong password | `auth.quick_login_user()` | Reuse `verify_login()` |
| V3 | Privilege escalation | GET /admin?role=admin | logged in as alice | `auth.can_access_admin()` | Role read from DB, URL ignored |
| V4 | IDOR | GET /profile/3 | logged in as alice | `auth.can_view_profile()` | Owner or real admin only |
| V5 | Reflected XSS | GET /search?q= | `<b id="xssmark">XSS_MARKER_42</b>` | `templates/search.html` (`|safe`) | Remove `|safe` (autoescape) |

The fixed build also uses a random `SECRET_KEY`, turns off `DEBUG`, hashes stored passwords, and clears the session before every login.

Try V5 in a browser: `http://127.0.0.1:5000/search?q=<script>alert('lab')</script>` shows an alert on the vulnerable build; the same query on http://127.0.0.1:5002 shows plain text.

## Architecture

- **Portal:** `app.py` only has routes. Every security decision is a function in `auth.py`, so the vulnerable and fixed builds differ almost only in that file (plus `config.py`, `seed.py`, `search.html` and one line in `app.py`). Database access goes through `db.py`, settings through `config.py`.
- **Templates:** every page extends `base.html` (sidebar layout) and uses the macros in `_components.html` (card, alert, field, button, badge, table, avatar, stat_tile, person_card). The two builds' templates differ only in the V5 line of `search.html`.
- **Login landing:** `app.py` `landing_page()` sends admins to /admin and everyone else to /dashboard. It is navigation only; /admin still runs `auth.can_access_admin()` on every request.
- **Testing tool:**
  - `client.py` — `LabClient`, the only way requests are sent. It can only reach the two portals in `TARGETS` (`http://127.0.0.1:5000` vulnerable, `http://127.0.0.1:5002` fixed); the UI passes a key, never a URL. 3-second timeout, redirects followed by hand only while they stay on the chosen target (max 3).
  - `checks/` — one file per check, registered with `@check(...)`. Each check makes its own `LabClient`, uses at most 5 requests, and decides only from page markers. An HTTP 200, a timeout or a crash is never reported as a finding.
  - `store.py` — saves to `pentest_tool/results.json`, exports CSV/JSON.
  - To add a check: create `checks/my_check.py` with a `@check(...)` function and import it at the bottom of `checks/__init__.py`. Run All, export and the report pick it up. An optional CSRF check (`checks/optional_csrf.py`) is included but off by default.

Result labels: `VULNERABLE`, `NOT VULNERABLE`, `INCONCLUSIVE` (couldn't prove either way), `ERROR` (portal unreachable or a check failed).

## Export evidence

1. In the tool, click **Run All** for each build.
2. **Export JSON** / **Export CSV** (top bar) and save the files into `evidence/`.
3. **Report** shows runs grouped by build; use Print → Save as PDF if needed.
4. Save screenshots as `evidence/before/V1_before.png`, `evidence/after/V1_after.png`, and so on.
5. Build the written report from the saved results:

```powershell
python pentest_tool/make_report.py     # writes evidence/report.md
```

## Known limitations

- Five passing tests do not mean the portal is production-secure. CSRF protection, rate limiting, account lockout, HTTPS and security headers are out of scope.
- The V5 check proves the payload is reflected unescaped; confirming the script actually runs is done by hand in the browser.
- The fixed build creates a new `SECRET_KEY` each start, so restarting it logs everyone out.
- Flask's built-in server is for local development only.

## Project layout

```
CLAUDE.md            rules + shared contract for Claude Code
brief.pdf            competition brief (add your copy here)
requirements.txt
docs/PLAYBOOK.md     the phase-by-phase Claude Code prompts and checklists
docs/CREDENTIALS.md  every login, what to enter for each test
vulnerable_app/      app.py, auth.py, db.py, config.py, seed.py, templates/
fixed_app/           same files with the fixes
pentest_tool/        app.py, client.py, store.py, make_report.py, checks/, templates/
evidence/            before/, after/, report.md, exported results
```
