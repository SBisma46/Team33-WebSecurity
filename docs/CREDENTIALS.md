# Credentials and what to enter

All accounts are fictional and exist only in the local `users.db` that `seed.py` creates.
If a login stops working, stop the portal, run its `seed.py` again, and restart it.

## Application A: Lab Portal (vulnerable http://127.0.0.1:5000, fixed http://127.0.0.1:5002)

| Who | Username | Password | Role | What they can open |
|---|---|---|---|---|
| Admin Alisha | `alisha` | `alisha123` | admin | Admin console (lands here after login), Dashboard, all profiles (1–4), Search |
| Admin Bisma | `bisma` | `bisma123` | admin | Admin console (lands here after login), Dashboard, all profiles (1–4), Search |
| Alice Khan | `alice` | `alice123` | user | Dashboard (lands here after login), own profile (/profile/2), Search |
| Bob Raza | `bob` | `bob123` | user | Dashboard (lands here after login), own profile (/profile/3), Search |

Profile IDs: 1 = alisha, 2 = alice, 3 = bob, 4 = bisma.

### How to log in

1. Open http://127.0.0.1:5000 (it goes to /login).
2. Type the username and password from the table and click **Log in**.
3. Admins (alisha, bisma) land on the **Admin console** at /admin. Users (alice, bob) land on the **Dashboard**, which also shows their own profile.
4. The dashboard shows `LOGGED_IN_AS: <username> ROLE: <role>` for everyone (admins can open it from the sidebar).
5. Use the left sidebar for Dashboard, My profile, Search directory and Logout. Admins also see Admin console, Administrators, Staff and Contacts.
6. On the Admin console, the Total / Admins / Staff tiles filter the people cards (`/admin?group=admin`, `?group=user`). The `group` value only changes what is shown; it never grants access.

The **Quick login** page (/quick-login on either port) takes the same usernames and passwords.

## Application B: Testing Tool (http://127.0.0.1:5001)

No login. The console shows both portals (online or offline, and which build each footer reports), plus the lab accounts table. Choose **Vulnerable portal** or **Fixed portal** in the header, then click **Run All** or **Run Test** on one card. **Verify Both (Before → After)** runs everything on both portals and opens the report. The inputs come prefilled:

| Check | Prefilled inputs |
|---|---|
| V1 SQL injection | username `alisha' --`, password `anything` |
| V2 Auth bypass | username `alice`, password `wrong-password` |
| V3 Privilege escalation | username `alice`, password `alice123`, role value `admin` |
| V4 IDOR | username `alice`, password `alice123`, own id `2`, other id `3`, other username `bob` |
| V5 XSS | q `<b id="xssmark">XSS_MARKER_42</b>` |

## Manual attack steps (vulnerable build, for screenshots)

| ID | What to enter | What you should see |
|---|---|---|
| V1 | /login → username `alisha' --`, password `anything` | Logged in as alisha (admin) without her password |
| V1 (bisma) | /login → username `bisma' --`, password `x` | Logged in as bisma (admin) |
| V2 | /quick-login → username `alice`, password empty or `wrong` | Logged in as alice |
| V3 | Log in as `alice` / `alice123`, open /admin, then /admin?role=admin | First ACCESS_DENIED, then ADMIN_PANEL_MARKER_7731 |
| V4 | Log in as `alice` / `alice123`, open /profile/3 (also /profile/1, /profile/4) | Bob's (or the admins') profile and email |
| V5 | Open `http://127.0.0.1:5000/search?q=<script>alert('lab')</script>` | An alert box pops up |

## Legitimate-use checks (fixed build)

| Test | Enter | Expected |
|---|---|---|
| Admin login | `alisha` / `alisha123`, then `bisma` / `bisma123` | Lands on the Admin console; Dashboard shows ROLE: admin |
| Admin panel | As either admin, open /admin | Admin panel with all 4 users |
| Admin views profiles | As either admin, open /profile/1 to /profile/4 | All open |
| User login | `alice` / `alice123`, `bob` / `bob123` | Lands on the Dashboard, ROLE: user, no Admin console link |
| Own profile | alice → /profile/2, bob → /profile/3 | Opens |
| Blocked | alice → /admin, /admin?role=admin, /profile/3 | ACCESS_DENIED |
| Wrong password | `alice` / `wrong` | "Invalid username or password." |
| V1 input | `alisha' --` / `anything` | Rejected |
| Search | /search?q=Khan | Shows "Alice Khan" |
| V5 input | the script URL above | Script shown as text, no alert |
