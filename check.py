import socket, sys, time, urllib.request

def http_check(url, timeout=5):
    start = time.time()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return {"check": "http", "target": url, "ok": r.status == 200,
                    "ms": round((time.time() - start) * 1000)}
    except Exception as e:
        return {"check": "http", "target": url, "ok": False, "error": str(e)}

def tcp_check(host, port, timeout=3):
    start = time.time()
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return {"check": "tcp", "target": f"{host}:{port}", "ok": True,
                    "ms": round((time.time() - start) * 1000)}
    except Exception as e:
        return {"check": "tcp", "target": f"{host}:{port}", "ok": False, "error": str(e)}

if __name__ == "__main__":
    usage = "usage: python check.py http <url> | python check.py tcp <host> <port>"
    if len(sys.argv) < 3:
        print(usage)
        sys.exit(2)
    kind = sys.argv[1]
    if kind == "http":
        result = http_check(sys.argv[2])
    elif kind == "tcp" and len(sys.argv) == 4:
        result = tcp_check(sys.argv[2], sys.argv[3])
    else:
        print(usage)
        sys.exit(2)
    print(result)
    sys.exit(0 if result["ok"] else 1)