# config.py - every setting for the portal lives here.

BUILD = "VULNERABLE"     # shown in the footer as "BUILD: VULNERABLE"
SECRET_KEY = "dev-weak"  # VULN: weak, hard-coded session signing key
DEBUG = True             # VULN: debug mode exposes tracebacks
HOST = "127.0.0.1"       # localhost only, never 0.0.0.0
PORT = 5000             # vulnerable portal; the fixed portal uses 5002 so both run together
SESSION_COOKIE = "vuln_session"  # own cookie name: browsers share cookies across ports on 127.0.0.1
