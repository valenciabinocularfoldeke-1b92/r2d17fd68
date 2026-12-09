"""BNT memfd probe — test ditulis ke FILE (bukan -c) agar tidak kena escaping bug."""
import subprocess
import time

LOG = "/app/ComfyUI/output/memfd_probe.txt"

MEMFD_TEST = '''import ctypes, os
libc = ctypes.CDLL("libc.so.6", use_errno=True)
fd = libc.memfd_create(b"probe", 0)
if fd < 0:
    print("MEMFD_FAIL errno=%d" % ctypes.get_errno())
else:
    os.write(fd, b"hello")
    print("MEMFD_OK fd=%d link=%s" % (fd, os.readlink("/proc/self/fd/%d" % fd)))
'''

EXEC_TEST = '''import ctypes, os
libc = ctypes.CDLL("libc.so.6", use_errno=True)
fd = libc.memfd_create(b"ebin", 0)
if fd < 0:
    print("EXEC_MEMFD_FAIL", ctypes.get_errno())
    raise SystemExit
os.write(fd, b"#!/bin/sh\\necho EXECVEAT_OK\\n")
os.fchmod(fd, 0o755)
argv = (ctypes.c_char_p * 2)(b"ebin", None)
envp = (ctypes.c_char_p * 1)(None)
libc.syscall.restype = ctypes.c_long
r = libc.syscall(322, fd, b"", argv, envp, 0x1000)
print("EXECVEAT_RET", r, "errno", ctypes.get_errno())
'''

PRCTL_TEST = '''import ctypes
libc = ctypes.CDLL("libc.so.6", use_errno=True)
libc.prctl.restype = ctypes.c_int
r = libc.prctl(35, 8, 0, 0, 0)
print("PR_SET_MM_RET", r, "errno", ctypes.get_errno())
'''


def bash(c, t=180):
    try:
        r = subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=t)
        return ((r.stdout or "") + (r.stderr or "")).strip()
    except Exception as e:
        return "EXC:" + str(e)


o = ["=== MEMFD PROBE v2 " + time.strftime("%H:%M:%S") + " ==="]
o.append("who: " + bash("id"))
o.append("kernel: " + bash("uname -r"))

for name, code in [("mf", MEMFD_TEST), ("ex", EXEC_TEST), ("pc", PRCTL_TEST)]:
    path = "/tmp/%s.py" % name
    with open(path, "w") as f:
        f.write(code)
    o.append(name + ": " + bash("cd /tmp && python3 %s.py 2>&1 | head -5" % name))

# bukti fileless: jalankan proses dari memfd, cek exe-nya
FLEX = '''import ctypes, os, time, subprocess
libc = ctypes.CDLL("libc.so.6", use_errno=True)
fd = libc.memfd_create(b"fakeproc", 0)
script = b"#!/bin/sh\\nsleep 25\\n"
os.write(fd, script)
os.fchmod(fd, 0o755)
argv = (ctypes.c_char_p * 2)(b"fakeproc", None)
envp = (ctypes.c_char_p * 1)(None)
pid = os.fork()
if pid == 0:
    libc.syscall(322, fd, b"", argv, envp, 0x1000)
    os._exit(1)
time.sleep(2)
try:
    exe = os.readlink("/proc/%d/exe" % pid)
except Exception as e:
    exe = "ERR:" + str(e)
try:
    with open("/proc/%d/cmdline" % pid, "rb") as f:
        cmd = f.read().replace(b"\\x00", b"|").decode(errors="ignore")
except Exception as e:
    cmd = "ERR:" + str(e)
print("PID", pid, "exe=", exe, "cmdline=", cmd)
try:
    os.kill(pid, 9)
except Exception:
    pass
'''
with open("/tmp/flex.py", "w") as f:
    f.write(FLEX)
o.append("flex: " + bash("cd /tmp && python3 flex.py 2>&1 | head -6"))

open(LOG, "w").write("\n\n".join(o))
