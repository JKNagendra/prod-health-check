import sys, time, urllib.request

def http_check(url, timeout=5):
    start = time.time()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return {"check": "http", "target": url, "ok": r.status == 200,
                    "ms": round((time.time() - start) * 1000)}
    except Exception as e:
        return {"check": "http", "target": url, "ok": False, "error": str(e)}

if __name__ == "__main__":
    result = http_check(sys.argv[1])
    print(result)
    sys.exit(0 if result["ok"] else 1)