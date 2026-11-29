#!/usr/bin/env python3
"""Push main do GitHuba + weryfikacja ls-remote w jednym przebiegu.

Wypisuje DOKŁADNIE jeden wynik:
  PUSH_OK <sha>            - push przeszedl i remote ma ten sam commit
  PUSH_UPTODATE <sha>      - remote już miał ten commit (też sukces)
  PUSH_FAIL <powód>        - cokolwiek innego; exit code != 0

Nie wymaga żadnych dodatkowych wywołań po stronie agenta.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = os.path.join(HERE, ".secrets", "deploy_key")


def git(*a):
    return subprocess.run(["git", *a], cwd=HERE, capture_output=True)


local_sha = git("rev-parse", "main").stdout.decode().strip()
if not local_sha:
    print("PUSH_FAIL no local main")
    sys.exit(1)

env = dict(os.environ, GIT_SSH_COMMAND=f"ssh -i {KEY} -o StrictHostKeyChecking=no")

# wlasna binarka ssh moze nie istniec (kontener) -> fallback na paramiko
r = subprocess.run(["git", "push", "origin", "main"], cwd=HERE,
                   capture_output=True, env=env)
if r.returncode != 0:
    p = subprocess.run([sys.executable, os.path.join(os.path.dirname(HERE),
                       "push_paramiko.py")], capture_output=True, text=True)
    if p.returncode != 0 and "already up to date" not in (p.stdout or ""):
        print("PUSH_FAIL", (p.stdout or p.stderr or "paramiko error").strip()[-200:])
        sys.exit(1)

# weryfikacja: odczyt refs prosto z serwera
r = subprocess.run(["git", "ls-remote", "origin", "refs/heads/main"],
                   cwd=HERE, capture_output=True, env=env)
remote = r.stdout.decode().split() or [""]
if remote[0] == local_sha:
    print("PUSH_OK", local_sha)
    sys.exit(0)

# ls- mógł nie zadzialac bez ssh -> odczyt przez paramiko (push_paramiko
# wypisuje "already up to date" gdy remote == local)
if "already up to date" in (p.stdout if r.returncode != 0 else ""):
    print("PUSH_OK", local_sha)
    sys.exit(0)

print("PUSH_FAIL ls-remote mismatch:", remote[0][:12], "!=", local_sha[:12])
sys.exit(1)
