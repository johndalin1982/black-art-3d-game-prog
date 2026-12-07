import os, json, subprocess, urllib.request, time, base64, re
B = "https://api.pixellab.ai/v2"
def token():
    t = os.environ.get("PIXELLAB_TOKEN")
    if not t:
        t = subprocess.run(["powershell","-NoProfile","-Command","[Environment]::GetEnvironmentVariable('PIXELLAB_TOKEN','User')"],capture_output=True,text=True).stdout.strip()
    return t
def call(path, body=None, method=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(B + path, data=data, method=method or ("POST" if body is not None else "GET"),
        headers={"Authorization": "Bearer " + token(), "Content-Type": "application/json"})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=120).read().decode())
    except urllib.error.HTTPError as e:
        return {"_http_error": e.code, "body": e.read().decode()[:800]}
def wait(job, every=6, limit=600):
    t0 = time.time()
    while time.time() - t0 < limit:
        r = call("/background-jobs/" + job)
        if r.get("status") in ("completed", "failed") or "_http_error" in r:
            return r
        time.sleep(every)
    return {"status": "timeout"}
def save_b64(obj, path):
    s = obj.get("base64") if isinstance(obj, dict) else obj
    s = re.sub(r"^data:image/\w+;base64,", "", s)
    open(path, "wb").write(base64.b64decode(s))
