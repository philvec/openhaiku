#!/usr/bin/env python3
"""Push main + weryfikacja remote w JEDNYM przebiegu (paramiko, bez binarki ssh).

Protokoll: polaczenie SSH do git-receive-pack na github.com. Odczytujemy caps
serwera (pierwszy pkt-line = SHA referencyjny) -> to jest aktualny remote SHA.
Jesli remote == local -> PUSH_UPTODATE. Wysylamy pack + update, czytamy
report-status. Wypisuje DOKLADNIE jeden wynik:
  PUSH_OK <sha> | PUSH_UPTODATE <sha> | PUSH_FAIL <powod>
exit 0 tylko przy sukcesie. Zadnych dodatkowych wywolan po stronie agenta.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = os.path.join(HERE, ".secrets", "deploy_key")
REF = b"refs/heads/main"


def git(*a):
    return subprocess.run(["git", *a], cwd=HERE, capture_output=True)


def rdline(chan):
    h = b""
    while len(h) < 4:
        d = chan.recv(4 - len(h))
        if not d:
            return None
        h += d
    n = int(h, 16)
    if n == 0:
        return b""
    b = b""
    while len(b) < n - 4:
        d = chan.recv(n - 4 - len(b))
        if not d:
            break
        b += d
    return b


def fail(msg):
    print("PUSH_FAIL", msg)
    sys.exit(1)


try:
    import paramiko
except ImportError:
    # sam sie przerzuc na uvx z paramiko, jeden przebieg
    if os.environ.get("_PAV_BOOTSTRAP") != "1":
        os.environ["_PAV_BOOTSTRAP"] = "1"
        os.execvp("uvx", ["uvx", "--with", "paramiko", "python", *sys.argv])
    fail("paramiko missing and uvx bootstrap failed")

local_sha = git("rev-parse", "main").stdout.decode().strip()
if not local_sha:
    fail("no local main")

key = paramiko.Ed25519Key.from_private_key_file(KEY)
c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
try:
    c.connect("github.com", 22, username="git", pkey=key,
              look_for_keys=False, allow_agent=False)
except Exception as e:
    fail(f"ssh connect: {e}")
chan = c.get_transport().open_session()
chan.exec_command("git-receive-pack 'philvec/openhaiku.git'")

# caps + lista refs serwera; pierwszy pkt-line to HEAD/first ref, szukamy main
server_refs = {}
first = rdline(chan)
if not first:
    fail("server closed at caps")
lines = [first]
while True:
    ln = rdline(chan)
    if not ln:
        break
    lines.append(ln)
for ln in lines:
    if ln.endswith(REF) or REF + b"\x00" in ln:
        server_refs["main"] = ln[:40].decode()
remote_sha = server_refs.get("main", "")

if remote_sha == local_sha:
    print("PUSH_UPTODATE", local_sha)
    sys.exit(0)

# pakiet pelnej historii (repo male, bez --thin)
p = subprocess.Popen(["git", "pack-objects", "--stdout", "--delta-base-offset",
                      "--revs"], cwd=HERE, stdin=subprocess.PIPE,
                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
pack = p.communicate((local_sha + "\n").encode())[0]
if not pack:
    fail("empty pack")

old = remote_sha.encode() if remote_sha else b"0" * 40
caps_ok = b"report-status" in first
cmd = old + b" " + local_sha.encode() + b" " + REF + (b"\0report-status\n" if caps_ok else b"\n")
chan.sendall(b"%04x" % (len(cmd) + 4) + cmd + b"0000")
chan.sendall(pack)
chan.sendall(b"0000")
chan.shutdown_write()

out = b""
while True:
    ln = rdline(chan)
    if ln is None or ln == b"":
        break
    out += (ln[1:] if ln[:1] in (b"\x01", b"\x02") else ln)
s = out.decode(errors="replace")
c.close()

if "unpack ok" not in s:
    fail("unpack: " + s.strip()[-160:])
if "ng " in s:
    fail("ref update ng: " + s.strip()[-160:])

# ostateczna weryfikacja: nowe polaczenie i odczyt caps (serwer mowi prawde)
chan2 = c2 = None
try:
    c2 = paramiko.SSHClient()
    c2.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c2.connect("github.com", 22, username="git", pkey=key,
               look_for_keys=False, allow_agent=False)
    chan2 = c2.get_transport().open_session()
    chan2.exec_command("git-receive-pack 'philvec/openhaiku.git'")
    after_main = ""
    for _ in range(64):
        ln = rdline(chan2)
        if not ln:
            break
        if REF in ln:
            after_main = ln[:40].decode()
            break
except Exception as e:
    fail(f"verify connect: {e}")
finally:
    if c2:
        c2.close()

if after_main == local_sha:
    print("PUSH_OK", local_sha)
    sys.exit(0)
fail(f"push unpacked ok but remote={after_main[:12]} != local={local_sha[:12]}")
