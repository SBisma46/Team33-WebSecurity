# config.py - every setting for the portal lives here.
import os

BUILD = "FIXED"                 # shown in the footer as "BUILD: FIXED"
SECRET_KEY = os.urandom(32)     # FIX: random 32-byte key each start (sessions reset on restart)
DEBUG = False                   # FIX: no debug tracebacks
HOST = "127.0.0.1"              # localhost only, never 0.0.0.0
PORT = 5002                     # fixed portal; the vulnerable portal uses 5000 so both run together
SESSION_COOKIE = "fixed_session"  # own cookie name: browsers share cookies across ports on 127.0.0.1
