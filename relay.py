import socket, threading, sys
LP=19000; TH="bnt-eu.afkpool.com"; TP=29545
print("RELAY START",LP,TH,TP,flush=True)
def pipe(a,b,tag):
    try:
        while True:
            d=a.recv(65536)
            if not d: break
            b.sendall(d)
    except Exception as e:
        print(tag,"pipe err",type(e).__name__,flush=True)
    finally:
        for s in (a,b):
            try: s.close()
            except Exception: pass
def handle(c, n):
    print("CONN",n,flush=True)
    try: u=socket.create_connection((TH,TP),timeout=10)
    except Exception as e:
        print("UPSTREAM_FAIL",e,flush=True); c.close(); return
    threading.Thread(target=pipe,args=(c,u,"c2u"),daemon=True).start()
    threading.Thread(target=pipe,args=(u,c,"u2c"),daemon=True).start()
srv=socket.socket(); srv.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
srv.bind(("0.0.0.0",LP)); srv.listen(64)
print("LISTENING",flush=True)
n=0
while True:
    c,_=srv.accept(); n+=1
    threading.Thread(target=handle,args=(c,n),daemon=True).start()
