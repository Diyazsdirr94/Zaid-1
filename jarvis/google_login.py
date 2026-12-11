import sys
from jarvis.google_auth import login
login(sys.argv[1] if len(sys.argv) > 1 else r"C:\Jarvis\secrets\client_secret.json")
print("Google sign-in saved.")
