import socket, subprocess

print("=== CPU ===")
print(subprocess.run(["nproc"], capture_output=True, text=True).stdout.strip())
print(subprocess.run(["bash","-lc","grep -m1 'model name' /proc/cpuinfo"],
                     capture_output=True, text=True).stdout.strip())
print(subprocess.run(["bash","-lc","grep -o -m1 'avx512[a-z]*' /proc/cpuinfo || echo no_avx512"],
                     capture_output=True, text=True).stdout.strip())
print("=== RAM ===")
print(subprocess.run(["bash","-lc","free -g | head -2"], capture_output=True, text=True).stdout.strip())
print("=== POOL ===")
try:
    ip = socket.gethostbyname("bnt-eu.afkpool.com")
    print("dns =", ip)
except Exception as e:
    print("DNS_FAIL", e)
    ip = None
if ip:
    s = socket.socket(); s.settimeout(8)
    print("tcp29545 connect_ex =", s.connect_ex((ip, 29545)))
    s.close()
print("=== EGRESS ===")
print(subprocess.run(["bash","-lc","curl -s -m 8 https://api.ipify.org"], capture_output=True, text=True).stdout.strip())
