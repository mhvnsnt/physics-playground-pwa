import json, re, subprocess, sys, os

def fetch(repo_path, out_name):
    out_json = f"/tmp/fetch_{out_name}.json"
    r = subprocess.run(["/opt/hatch/bin/github", "call-read-tool", "--name", "get_file_contents",
                        "--arguments-json", json.dumps({"owner": "mhvnsnt", "repo": "physics-playground-pwa", "path": repo_path})],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(out_name, "CLI FAILED rc", r.returncode, (r.stdout + r.stderr)[:200])
        return False
    d = json.loads(r.stdout)
    txt = d["result"]["content"][0]["text"]
    m = re.search(r"https://\S+", txt)
    if not m:
        print(out_name, "NO URL:", txt[:200])
        return False
    url = m.group(0)
    dest = f"/home/hatch/workspace/hold-none-work/src/{out_name}"
    c = subprocess.run(["curl", "-sL", "-o", dest, "-w", "http=%{http_code} bytes=%{size_download}", url],
                       capture_output=True, text=True)
    print(out_name, c.stdout, "local:", os.path.getsize(dest) if os.path.exists(dest) else 0)
    return True

jobs = [
    ("examples/ryusan/Ryusan.glb", "Ryusan.glb"),
    ("examples/chatur/Chatur.glb", "Chatur.glb"),
    ("examples/pond/Pond.glb", "Pond.glb"),
    ("examples/menajerii/Menajerii.glb", "Menajerii.glb"),
    ("examples/megami/Megami.glb", "Megami.glb"),
]
for path, name in jobs:
    ok = fetch(path, name)
    if not ok:
        print("RETRY", name)
        fetch(path, name)
print("FETCH_DONE")
