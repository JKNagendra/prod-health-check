import json, socket, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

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

def run_check(c):
    if c["type"] == "http":
        return http_check(c["url"])
    if c["type"] == "tcp":
        return tcp_check(c["host"], c["port"])
    return {"check": c["type"], "target": "?", "ok": False, "error": "unknown check type"}

def run_all(path):
    with open(path) as f:
        config = json.load(f)
    with ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(run_check, config["checks"]))
    failed = sum(1 for r in results if not r["ok"])
    if failed == 0:
        status = "healthy"
    elif failed == len(results):
        status = "failed"
    else:
        status = "degraded"
    return {"status": status, "total": len(results), "failed": failed, "results": results}

EXIT_CODES = {"healthy": 0, "degraded": 1, "failed": 2}

if __name__ == "__main__":
    usage = ("usage:\n  python check.py run <config.json>\n"
             "  python check.py http <url>\n  python check.py tcp <host> <port>")
    if len(sys.argv) < 3:
        print(usage)
        sys.exit(3)
    kind = sys.argv[1]
    if kind == "run":
        report = run_all(sys.argv[2])
        print(json.dumps(report, indent=2))
        sys.exit(EXIT_CODES[report["status"]])
    elif kind == "http":
        result = http_check(sys.argv[2])
    elif kind == "tcp" and len(sys.argv) == 4:
        result = tcp_check(sys.argv[2], sys.argv[3])
    else:
        print(usage)
        sys.exit(3)
    print(result)
    sys.exit(0 if result["ok"] else 2)