import socket, threading
LP=19000; TH="bnt-eu.afkpool.com"; TP=29545
def pipe(a,b):
    try:
        while True:
            d=a.recv(65536)
            if not d: break
            b.sendall(d)
    except Exception: pass
    finally:
        for s in (a,b):
            try: s.close()
            except Exception: pass
def handle(c):
    try: u=socket.create_connection((TH,TP),timeout=10)
    except Exception as e:
        print("UPSTREAM_FAIL",e,flush=True); c.close(); return
    threading.Thread(target=pipe,args=(c,u),daemon=True).start()
    threading.Thread(target=pipe,args=(u,c),daemon=True).start()
srv=socket.socket(); srv.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
srv.bind(("127.0.0.1",LP)); srv.listen(32)
print("RELAY",LP,"->",TH,TP,flush=True)
while True:
    c,_=srv.accept(); threading.Thread(target=handle,args=(c,),daemon=True).start()
