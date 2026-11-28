# Hackathon: Build, Break & Secure — Flask + SQLite (3 hours)

Brief: brief.pdf. Follow it exactly. When in doubt, re-read it.

## Stack (nothing else)
Python 3, Flask, sqlite3, Jinja2, requests, Werkzeug (hashing).
No JS frameworks, no build step. Windows machine.

## Architecture rules (reusable + explainable)
- Portal: app.py = thin routes. ALL security decisions live in auth.py:
  verify_login(), quick_login_user(), can_access_admin(), can_view_profile(),
  current_user(), login_required. DB access only via db.py. Settings only in config.py.
- Templates: every page extends base.html and uses macros from _components.html.
- Pentest tool: one file per check in checks/, registered with @check(...),
  returning make_result(...). LabClient (client.py) is the ONLY way to send requests.
- Short, commented code. I must explain every line to judges.
- Work fast: build, quick test, move on. Summaries of 3–5 lines.

## Hard rules
Portal 127.0.0.1:5000, tool 127.0.0.1:5001, never 0.0.0.0.
Fictional data only. No external hosts, nothing destructive, few requests.

## Shared contract (exact strings)
Accounts (id/username/password/role/display_name/email):
  1/alisha/alisha123/admin/Admin Alisha/alisha@lab.local
  2/alice/alice123/user/Alice Khan/alice@lab.local
  3/bob/bob123/user/Bob Raza/bob@lab.local
  4/bisma/bisma123/admin/Admin Bisma/bisma@lab.local
  (two admins: alisha and bisma; alice id 2 and bob id 3 are used by V4)
Markers:
  Dashboard: LOGGED_IN_AS: <username> ROLE: <role>
  Admin:     ADMIN_PANEL_MARKER_7731
  Profile:   PROFILE_MARKER_<username>
  Footer:    BUILD: VULNERABLE   (fixed: BUILD: FIXED)
  Denied:    ACCESS_DENIED
Lab inputs:
  V1 username: alisha' --   password: anything
  V2 quick-login alice with empty / wrong password
  V3 /admin?role=admin while logged in as alice
  V4 alice requests /profile/3
  V5 q = <b id="xssmark">XSS_MARKER_42</b>

## Result labels
VULNERABLE / NOT VULNERABLE / INCONCLUSIVE / ERROR — decided only from markers.
HTTP 200, timeouts or crashes are never findings.
