# config.py - every setting for the portal lives here.

BUILD = "VULNERABLE"     # shown in the footer as "BUILD: VULNERABLE"
SECRET_KEY = "dev-weak"  # VULN: weak, hard-coded session signing key
DEBUG = True             # VULN: debug mode exposes tracebacks
HOST = "127.0.0.1"       # localhost only, never 0.0.0.0
PORT = 5000
