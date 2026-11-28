# Build, Break & Secure — Claude Code Playbook (Flask + Skills)

## How to use this playbook

Build both apps with Flask + SQLite + Jinja + requests, driven by five Claude Code prompts, one per phase. Each prompt names the skills to call with it. Copy a prompt, paste it into the Claude Code panel in VS Code, wait for the summary, test, then move on.

> This ZIP already contains the finished, tested code from these prompts. Use the prompts to rebuild, to change things, or to understand each part before explaining it to judges.

**Accounts:** two admins, `alisha` / `alisha123` and `bisma` / `bisma123`, plus users `alice` / `alice123` and `bob` / `bob123`. Full list and test inputs: `docs/CREDENTIALS.md`. The V1 lab input is now `alisha' --`.

**Reuse is built into the structure:**

- **Portal:** every security decision lives in one file, `auth.py`. The vulnerable and fixed portals differ almost only there, so each fix is a small, explainable diff.
- **Templates:** every page extends `base.html` and uses shared Jinja macros from `_components.html` (card, alert, field, button, badge, table).
- **Testing tool:** each check is a small file registered with `@check(...)`. Run All, export and the report work for any check you add, including the optional CSRF check.

**Working rules in Claude Code:**

1. Turn on plan mode (Shift + Tab) for Phases 1 and 2 so you approve the plan before code is written.
2. Type `/clear` before each new phase. CLAUDE.md is read again automatically.
3. If there's an error, paste it with: `fix this, explain the cause in one line`.
4. Allow edits for the session when Claude Code asks, so you aren't approving every file.

### 180-minute schedule

All code is written by minute 90; fixes and evidence fill the rest.

| Minutes | Block |
|---|---|
| 0–10 | Setup + skills check (P0) |
| 10–45 | Vulnerable portal (P1) |
| 45–90 | Testing tool (P2) |
| 90–105 | Before-fix evidence |
| **105–130** | **Fixed portal (P3)** |
| 130–145 | After-fix evidence |
| 145–165 | Docs + ZIP (P4) |
| 165–180 | Buffer + quiz (P5) |

The fixed portal is highlighted because remediation is worth 20 marks and is the first tie-breaker. Protect that time.

## Setup and project structure

Setup takes about 5 minutes. Open the VS Code terminal (Ctrl + backtick) and run the commands below. If `python` isn't found, use `py` everywhere.

```powershell
python --version
python -m pip install flask requests
python -c "import flask, requests, sqlite3; print('READY')"
mkdir TeamID_WebSecurity
cd TeamID_WebSecurity
code -r .
```

Copy the brief into this folder as `brief.pdf` so Claude Code can read it. SQLite comes with Python. Skip the virtual environment today.

Claude Code creates this layout during the phases:

```text
TeamID_WebSecurity/
├── CLAUDE.md               rules + shared contract (Claude reads it every session)
├── brief.pdf
├── requirements.txt        flask, requests
├── README.md
├── vulnerable_app/
│   ├── app.py              thin routes only
│   ├── auth.py             ALL security logic (V1–V4)
│   ├── db.py               get_db(), query_one(), query_all()
│   ├── config.py           BUILD, SECRET_KEY, DEBUG
│   ├── seed.py             re-runnable reset of users.db
│   └── templates/
│       ├── base.html       layout, nav, BUILD footer
│       ├── _components.html   macros: card, alert, field, button
│       └── login, quick_login, dashboard, admin, profile, search .html
├── fixed_app/              same files; changes in auth.py, config.py, seed.py, search.html, app.py login
├── pentest_tool/
│   ├── app.py              dashboard routes, port 5001
│   ├── client.py           LabClient: the only way to send requests
│   ├── store.py            results.json, CSV/JSON export
│   ├── checks/
│   │   ├── __init__.py     @check registry, make_result(), login(), detect_build()
│   │   └── v1_sqli.py, v2_auth_bypass.py, v3_privesc.py, v4_idor.py, v5_xss.py
│   └── templates/          base.html, _components.html, index.html, report.html
└── evidence/
    ├── before/
    └── after/
```

## CLAUDE.md (create in the project root, paste as is)

This file is the shared reference for every phase. Claude Code reads it at the start of each session, so the rules and exact marker strings stay the same between the portal and the testing tool. It is already included at the root of this ZIP.

## Claude Code prompts, phase by phase

Paste each block as one message. Before Phases 2, 3 and 4, send /clear on its own first. A skill named with `/` in a prompt loads that skill for the task. Skills not mentioned here are listed in the skill map at the end with the reason they're left out.

### Phase 0 — Check skills and contract (min 0–10)

Skills: `/using-agent-skills`, `/context-engineering`, `/api-and-interface-design`

```text
/using-agent-skills List the skills you can see and confirm these load:
security-and-hardening, code-review-and-quality, code-simplification,
frontend-ui-engineering, api-and-interface-design, playwright-cli, find-docs.

Then /context-engineering read CLAUDE.md and brief.pdf. Tell me anything in
CLAUDE.md that is missing or conflicts with the brief (routes, markers,
labels, ports). Fix CLAUDE.md only if something is wrong.

Then /api-and-interface-design check that the route list in brief section 4
and the markers in CLAUDE.md form a clear contract the testing tool can rely
on. Reply in under 10 lines. No code yet.
```

### Phase 1 — Vulnerable portal (min 10–45, plan mode on)

Skills: `/frontend-ui-engineering` for the shared template components, `/find-docs` only if stuck.

```text
Read CLAUDE.md and brief.pdf sections 4–5. Build vulnerable_app/ using the
CLAUDE.md architecture. Show me a short plan first, then build.

config.py: BUILD="VULNERABLE", SECRET_KEY="dev-weak", DEBUG=True.

db.py: get_db() (sqlite3, row_factory=sqlite3.Row, path relative to this
file), query_one(sql, params=()), query_all(sql, params=()).

seed.py: delete and recreate users.db with the 3 accounts from CLAUDE.md,
plaintext passwords. Re-runnable. Print the accounts when done.

auth.py (comment each flaw "# VULN Vx: <why>"):
- verify_login(u, p) -> V1: f-string SQL
  SELECT * FROM users WHERE username='{u}' AND password='{p}'
- quick_login_user(u, p) -> V2: returns the user if the username exists,
  ignores p
- can_access_admin(user, args) -> V3: True if user role is admin OR
  args.get("role") == "admin"
- can_view_profile(user, profile_id) -> V4: always True when logged in
- current_user() and a login_required decorator

app.py, routes exactly per brief section 4:
  GET / -> redirect /login
  GET/POST /login, GET/POST /quick-login (store user id, username, role
  in session on success; show an alert macro on failure)
  GET /dashboard -> LOGGED_IN_AS marker
  GET /admin -> ADMIN_PANEL_MARKER_7731, or ACCESS_DENIED with 403
  GET /profile/<int:id> -> display_name, email, PROFILE_MARKER_<username>;
     404 page if no such user
  GET /search?q= -> results page
  POST /logout -> session.clear(), redirect /login
  Wrap DB errors so a bad input shows an error page, never a crash.
  app.run(host="127.0.0.1", port=5000, debug=config.DEBUG)

Templates with /frontend-ui-engineering (keep it minimal):
- base.html: nav (Dashboard, Admin, My profile, Search, Logout form),
  flash/alert area, footer "BUILD: {{ build }}" via a context processor,
  one small <style> block, purple + white, readable, no external CSS/JS.
- _components.html macros: card(title), alert(kind, msg),
  field(name, label, type="text", value=""), button(label, kind="primary").
- Every page extends base.html and uses the macros.
- search.html -> V5: {{ q|safe }} with {# VULN V5 #}.

When done: give me the 2 run commands and the exact browser steps to
trigger each of V1–V5 by hand.
```

You test: `python vulnerable_app/seed.py`, then `python vulnerable_app/app.py`. Try each flaw in the browser before moving on.

### Phase 2 — Testing tool (min 45–90, plan mode on)

Skills: `/frontend-ui-engineering`, `/performance-optimization` (keep the request count small), then `/code-review-and-quality` and `/break-ui` as checks.

```text
Read CLAUDE.md and brief.pdf sections 6–7. Build
pentest_tool/ on 127.0.0.1:5001. Show a short plan first.

client.py — class LabClient:
- TARGET = "http://127.0.0.1:5000" constant, shown read-only in the UI
- own requests.Session, timeout=3, allow_redirects=False
- follow redirects manually only if Location stays on TARGET (max 3 hops)
- get(path, params=None) / post(path, data=None) return (response, error)
  and never raise; count requests (self.count)

checks/__init__.py:
- CHECKS = {} registry and @check(id, name, route, method, expected_secure,
  inputs={...defaults}) decorator
- make_result(...) -> {id, name, route, method, timestamp, inputs,
  expected_secure, observed, status, evidence (<=200 chars, never cookies
  or passwords), build, request_count}
- helpers: login(client, u, p), detect_build(client) reading the BUILD
  footer from /login, has(resp, marker)
- target unreachable -> status ERROR; anything unclear -> INCONCLUSIVE

One file per check, each with a NEW LabClient, decided only from markers:
- v1_sqli: wrong-password baseline must fail -> injected login ->
  GET /dashboard -> VULNERABLE only if LOGGED_IN_AS appears
- v2_auth_bypass: POST /quick-login alice + empty/wrong password ->
  GET /dashboard -> VULNERABLE only if "LOGGED_IN_AS: alice" appears
- v3_privesc: login alice -> GET /admin expect ACCESS_DENIED ->
  GET /admin?role=admin -> VULNERABLE only if ADMIN_PANEL_MARKER_7731
- v4_idor: login alice -> /profile/2 expect PROFILE_MARKER_alice ->
  /profile/3 -> VULNERABLE only if PROFILE_MARKER_bob
- v5_xss: GET /search?q=<marker> -> raw marker present = VULNERABLE with
  note "reflected unescaped - confirm execution manually in browser";
  escaped form (&lt;b) present = NOT VULNERABLE

store.py: append to results.json, load_all(), to_csv(), clear().

app.py routes: GET / dashboard, POST /run/<id>, POST /run-all,
GET /export.json, GET /export.csv, GET /report, POST /clear.

UI with /frontend-ui-engineering, reusing macros: card, field, button,
status_badge(status) (red VULNERABLE, green NOT VULNERABLE, grey
INCONCLUSIVE, amber ERROR), results_table(rows). One card per registered
check showing only the inputs it needs, prefilled from defaults, with a
Run Test button; a Run All button; results table with ID, route, time,
expected secure behavior, observed, status, evidence. report.html is
printable and groups runs by build (VULNERABLE vs FIXED).

Apply /performance-optimization only to keep each check at <=5 requests.
When done: tell me how to run it and what I should see.
```

Then two quick checks, one message each:

```text
/code-review-and-quality Review pentest_tool/checks only: can any check
report VULNERABLE from a plain 200, a timeout or a missing marker? Fix
real bugs only.
```

```text
/break-ui Try the tool dashboard with empty inputs, the portal stopped,
and Run All twice. List what breaks, fix only crashes.
```

### Phase 3 — Fixed portal (min 105–130)

Skills: `/security-and-hardening` (main fix work), `/deprecation-and-migration` (copy safely, keep the contract), then `/code-review-and-quality`.

```text
Read CLAUDE.md and brief.pdf section 9.
Use /deprecation-and-migration: copy vulnerable_app to fixed_app without
changing any route, marker, template name or response code a check
relies on.

Then with /security-and-hardening change ONLY these places, replacing
each "# VULN" with "# FIX Vx: <control applied>":
- config.py: BUILD="FIXED", SECRET_KEY=os.urandom(32), DEBUG=False
- seed.py: store generate_password_hash(password)
- auth.py
  V1 verify_login: parameterized "SELECT * FROM users WHERE username = ?"
     then check_password_hash
  V2 quick_login_user: just return verify_login(u, p) (same logic)
  V3 can_access_admin: load the role from the DB by session user id;
     ignore args completely
  V4 can_view_profile: allow only the owner or a genuine admin
- app.py: session.clear() before setting session on every login
- search.html V5: remove |safe so autoescape works

Show a short diff summary vulnerable_app vs fixed_app, then list the
legitimate-use checks I must do by hand.
```

```text
/code-review-and-quality Review fixed_app/auth.py only. Confirm each fix
matches brief section 9 and that admin login, admin -> /admin and
alice -> /profile/2 still work. Report only.
```

### Phase 4 — Docs and evidence report (min 145–165)

Skills: `/antislop-copywriting` for clear README wording, `/code-simplification` for a last tidy if time allows.

```text
Read CLAUDE.md and brief.pdf sections 10 and 13.
- requirements.txt: flask, requests
- README.md (use /antislop-copywriting: short, plain, specific):
  setup, seed/reset, run commands (vulnerable then fixed on 5000, one at a
  time; tool on 5001), dummy accounts, lab inputs, architecture (auth.py
  holds all security logic; checks registry), how to export evidence,
  known limitations (5 passing tests does not mean production-secure).
- evidence/report.md: one record per V1–V5 using the section 10 template
  (finding/route, before fix, remediation, after fix), filled ONLY from
  pentest_tool/results.json, referencing screenshot files in
  evidence/before and evidence/after. Never invent a result; write
  "not captured" if something is missing.
```

> In this ZIP, `python pentest_tool/make_report.py` rebuilds `evidence/report.md` from `results.json` automatically.

Optional, only if 10+ minutes remain:

```text
/code-simplification Simplify vulnerable_app, fixed_app and pentest_tool
without changing behavior, routes or markers. Then re-run nothing - just
list what changed.
```

### Phase 5 — Practise explaining (last minutes)

```text
Quiz me fast on V1–V5: root cause, the exact function in auth.py or the
template line, why the lab input works, and why the fix stops it.
One question at a time, correct me in one line.
```

## Evidence and submission (done by you)

These steps are worth 15 + 20 marks, and Claude Code can't do them for you. Save every screenshot into `evidence/before/` or `evidence/after/` with the vulnerability ID in the file name (for example `V3_before.png`).

**Before fix (min 90–105)**

- [ ] Terminal 1: `python vulnerable_app/seed.py`, then `python vulnerable_app/app.py`
- [ ] Terminal 2: `python pentest_tool/app.py`, open http://127.0.0.1:5001
- [ ] Click Run All, screenshot the results table, open /report and screenshot it
- [ ] V5 by hand: open `http://127.0.0.1:5000/search?q=<script>alert('lab')</script>` and screenshot the alert box
- [ ] Press F12, open the Network tab, log in with the V1 input, and screenshot the request and response (required for at least one case)
- [ ] Confirm by hand in the browser: V2 quick-login, V3 role in URL, V4 profile/3
- [ ] Optional: `/playwright-cli screenshot http://127.0.0.1:5000/dashboard, /admin?role=admin and /profile/3 after logging in as alice; save to evidence/before`

**After fix (min 130–145)**

- [ ] Stop the vulnerable portal (Ctrl + C), run `python fixed_app/seed.py` and `python fixed_app/app.py`
- [ ] Click Run All: all five should show NOT VULNERABLE with build FIXED. Screenshot it.
- [ ] Legitimate-use checks: valid login works, admin opens /admin, alice opens /profile/2, a normal search shows the text as typed
- [ ] Open the V5 URL again and screenshot that the script shows as text and no alert appears
- [ ] Export JSON and CSV from the tool into `evidence/`

**Submit (min 165–175)**

- [ ] README and evidence/report.md done (Phase 4) — run `python pentest_tool/make_report.py`
- [ ] Delete `__pycache__` folders
- [ ] Rename `TeamID` to your real Team ID, then run this from inside the project folder: `Compress-Archive -Path * -DestinationPath ..\TeamID_WebSecurity.zip`
- [ ] Open the ZIP and check it holds vulnerable_app, fixed_app, pentest_tool, evidence, requirements.txt and README.md

**If something breaks:** paste the full error into Claude Code with "fix this, explain the cause in one line". If the data looks wrong, rerun `seed.py`.

## Skill map: all 43 installed skills

17 skills have a real job in this competition. The rest are for design and animation, which isn't marked here, so the bonus polish pass is the only place they appear. Run it only if every mandatory item is done with 15+ minutes left.

| Skill | Where it's used | Why |
|---|---|---|
| using-agent-skills | Phase 0 | Confirms skills loaded |
| find-skills | If a skill seems missing | Finds and reinstalls it |
| context-engineering | Phase 0 | Checks CLAUDE.md against the brief |
| api-and-interface-design | Phase 0 | Locks the routes and markers contract |
| frontend-ui-engineering | Phases 1, 2 | Shared Jinja macros, clean dashboard |
| find-docs | Any phase, if stuck | Flask / requests docs |
| performance-optimization | Phase 2 | Keeps checks at 5 requests or fewer |
| code-review-and-quality | Phases 2, 3 | Catches wrong pass/fail logic, checks fixes |
| break-ui | Phase 2 | Empty inputs, portal down, double runs |
| security-and-hardening | Phase 3 | Applies and reviews the five fixes |
| deprecation-and-migration | Phase 3 | Safe copy from vulnerable to fixed, contract kept |
| playwright-cli | Evidence | Optional automatic screenshots |
| antislop-copywriting | Phase 4 | Plain, specific README |
| code-simplification | Phase 4 (optional) | Simpler code is easier to explain |
| antislop-code | Bonus pass | Removes AI-looking code noise |
| refactoring-ui | Bonus pass | Spacing and hierarchy on the dashboard |
| web-design-guidelines | Bonus pass | Accessibility and form basics |
| antislop-ui, anti-ui-slop, design-taste-frontend, hue, impeccable, apple-design, hallmark, emil-design-eng, learn-taste, modern-web-guidance | Skip, or one of them in the bonus pass | Visual style earns no marks |
| animate, animation-performance, animation-vocabulary, choreograph, find-animation-opportunities, improve-animations, remove-animations, review-animations, gestures, ask-sonner | Skip | No animation needed in a 3-hour security task |
| antislop, antislop-human, antislop-layoutmobile, mobile-native | Skip | Mobile and general writing, not in scope |
| diagram-design | Skip, or a README diagram if time is left | Not required |
| chrome-extensions | Skip | Not relevant |

**Bonus polish pass prompt (only with 15+ minutes spare):**

```text
/refactoring-ui and /web-design-guidelines: improve spacing, labels and
contrast of pentest_tool/templates only. Keep purple + white, keep every
route, form field name and marker unchanged. Then /antislop-code on
pentest_tool to remove dead code and noisy comments. Stop after 10 minutes
of changes and tell me what changed.
```

After any polish, click Run All once more to confirm nothing broke.
