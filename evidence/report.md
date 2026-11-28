# Evidence report

Generated from `pentest_tool/results.json`. Nothing here is written by hand; a missing run or screenshot says "not captured".

## V1 — SQL injection in login

- **Finding / route:** POST /login
- **Before fix:** **VULNERABLE** at 2026-11-28 13:38:16 (5 requests). Observed: injected username logged in without the password. Evidence: `HTTP 200: ... class="sec-badge"><code class="marker">LOGGED_IN_AS: alisha ROLE: admin</code><svg class="i...`
  - Screenshots: not captured
- **Remediation:** auth.py verify_login(): f-string SQL replaced by a parameterized query (`WHERE username = ?`) plus check_password_hash(); seed.py stores hashed passwords.
- **After fix:** **NOT VULNERABLE** at 2026-11-28 13:38:32 (5 requests). Observed: injected login rejected; dashboard not reachable. Evidence: `HTTP 200: ...="alert alert-error" role="alert"><span>Invalid username or password.</span><svg class=...`
  - Screenshots: not captured

## V2 — Authentication bypass in quick login

- **Finding / route:** POST /quick-login
- **Before fix:** **VULNERABLE** at 2026-11-28 13:38:16 (4 requests). Observed: logged in as alice without the correct password. Evidence: `HTTP 200: ... class="sec-badge"><code class="marker">LOGGED_IN_AS: alice ROLE: user</code><svg class="icon" view...`
  - Screenshots: not captured
- **Remediation:** auth.py quick_login_user(): now returns verify_login(u, p), so the password is always checked.
- **After fix:** **NOT VULNERABLE** at 2026-11-28 13:38:32 (4 requests). Observed: quick login rejected the wrong password. Evidence: `HTTP 200: ...t-error" role="alert"><span>Quick login failed.</span><svg class="icon" viewBox="0 0 2...`
  - Screenshots: not captured

## V3 — Privilege escalation via ?role=admin

- **Finding / route:** GET /admin?role=admin
- **Before fix:** **VULNERABLE** at 2026-11-28 13:38:16 (5 requests). Observed: normal user opened the admin panel by adding ?role=admin. Evidence: `HTTP 200: ... class="sec-badge"><code class="marker">ADMIN_PANEL_MARKER_7731</code><svg class="icon" viewBox="0 0 24...`
  - Screenshots: not captured
- **Remediation:** auth.py can_access_admin(): role is loaded from the DB by session user id; URL args are ignored.
- **After fix:** **NOT VULNERABLE** at 2026-11-28 13:38:33 (5 requests). Observed: ?role=admin ignored; still ACCESS_DENIED. Evidence: `HTTP 403: ...="alert alert-error" role="alert"><span>ACCESS_DENIED</span><svg class="icon" viewBox="0 0 24...`
  - Screenshots: not captured

## V4 — IDOR on user profiles

- **Finding / route:** GET /profile/3
- **Before fix:** **VULNERABLE** at 2026-11-28 13:38:16 (5 requests). Observed: alice read bob's profile. Evidence: `HTTP 200: ... class="sec-badge"><code class="marker">PROFILE_MARKER_bob</code><svg class="icon" viewBox="0 0 24...`
  - Screenshots: not captured
- **Remediation:** auth.py can_view_profile(): only the profile owner or a genuine admin (role from DB) may view it.
- **After fix:** **NOT VULNERABLE** at 2026-11-28 13:38:33 (5 requests). Observed: other profile blocked with ACCESS_DENIED. Evidence: `HTTP 403: ...="alert alert-error" role="alert"><span>ACCESS_DENIED</span><svg class="icon" viewBox="0 0 24...`
  - Screenshots: not captured

## V5 — Reflected XSS in search

- **Finding / route:** GET /search?q=
- **Before fix:** **VULNERABLE** at 2026-11-28 13:38:16 (2 requests). Observed: reflected unescaped - confirm execution manually in browser. Evidence: `HTTP 200: ...> </div> <p>Results for: <b id="xssmark">XSS_MARKER_42</b></p> <section class="card "> ...`
  - Screenshots: not captured
- **Remediation:** templates/search.html: removed `|safe`, so Jinja autoescape renders the input as text.
- **After fix:** **NOT VULNERABLE** at 2026-11-28 13:38:33 (2 requests). Observed: payload reflected HTML-escaped (&lt;b ...). Evidence: `HTTP 200: ...ut id="q" name="q" type="search" value="&lt;b id=&#34;xssmark&#34;&gt;XSS_MARKER_42&l...`
  - Screenshots: not captured

## Limitations

Five passing tests do not mean the portal is production-secure. No CSRF protection, rate limiting or HTTPS is in scope for this lab.
