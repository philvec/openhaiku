#!/usr/bin/env python3
"""Push main + weryfikacja remote w jednym przebiegu: zwykly git + ssh z deploy key, bez paramiko.

Uruchamiaj: uv run --no-project python push_and_verify.py
Wynik (jedna linia): PUSH_OK <sha> / UPTODATE <sha> / FAIL <powod>.
"""
import os
import shutil
import subprocess
import sys

REPO = os.path.dirname(os.path.abspath(__file__))
KEY = os.path.join(REPO, ".secrets", "deploy_key")
REF = "refs/heads/main"
ENV = dict(
    os.environ,
    GIT_SSH_COMMAND=f"ssh -i {KEY} -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new",
)


def git(*a, timeout=90):
    return subprocess.run(["git", *a], cwd=REPO, env=ENV, capture_output=True, text=True, timeout=timeout)


def remote_sha():
    r = git("ls-remote", "origin", REF)
    if r.returncode:
        return None
    return r.stdout.split()[0] if r.stdout.strip() else ""


def main():
    if not shutil.which("ssh"):
        print("FAIL brak binarki ssh (apt-get install -y openssh-client)")
        return 1
    local = git("rev-parse", REF).stdout.strip()
    before = remote_sha()
    if before is None:
        print("FAIL ls-remote nie dziala")
        return 1
    if before == local:
        print(f"UPTODATE {local[:7]}")
        return 0
    p = git("push", "origin", "main")
    after = remote_sha()
    if after == local:
        print(f"PUSH_OK {local[:7]}")
        return 0
    err = (p.stderr or p.stdout).strip().splitlines()
    print(f"FAIL push rc={p.returncode}: {err[-1] if err else 'brak komunikatu'}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
