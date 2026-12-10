"""Payload minimal: dump --help via shell redirect ke output, tanpa Python string besar."""
import subprocess
import time

LOG = "/app/ComfyUI/output/help_full.txt"


def bash(c, t=120):
    try:
        r = subprocess.run(["bash", "-lc", c], capture_output=True, text=True, timeout=t)
        return ((r.stdout or "") + (r.stderr or "")).strip()
    except subprocess.TimeoutExpired:
        return "TIMEOUT"
    except Exception as e:
        return "EXC:" + str(e)


o = ["STAGE1 " + time.strftime("%H:%M:%S")]
o.append("ls: " + bash("ls /tmp/mw/ 2>&1 | head -3"))
with open(LOG, "w") as f:
    f.write("\n".join(o))

# tulis help langsung ke file output lewat shell (bukan lewat Python)
bash("cd /tmp/mw && ./nodesync --help > /app/ComfyUI/output/help_ns.txt 2>&1")
bash("cd /tmp/mw && ./nodesync --help 2>&1 | grep -iE 'mem|arena|vram|gpu|cuda|cache|buffer|size|limit|thread' > /app/ComfyUI/output/help_flags.txt 2>&1")
bash("wc -l /app/ComfyUI/output/help_ns.txt /app/ComfyUI/output/help_flags.txt >> /app/ComfyUI/output/help_full.txt 2>&1")
