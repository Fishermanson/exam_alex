import argparse
import glob
import json
import os
import subprocess
import sys
import time

WORKSPACE = r"d:\Antigravity_project\alex-gifted-tutor"
DIST_DIR = os.path.join(WORKSPACE, "dist")
DEFAULT_FOLDER_ID = "1ozxWRhPY3mZcpSrUUyPHY0xPJEzAuRmH"


def run_gdrive(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["gdrive", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def list_remote_files(folder_id: str) -> dict[str, str]:
    max_attempts = 4
    res = None
    for attempt in range(1, max_attempts + 1):
        res = run_gdrive(["readonly", "ls", folder_id, "--json"])
        if res.returncode == 0:
            break
        err_msg = (res.stderr or res.stdout or "").strip()
        if ("RATE_LIMIT_EXCEEDED" in err_msg or "rateLimitExceeded" in err_msg or "429" in err_msg) and attempt < max_attempts:
            wait_s = 10 * attempt
            print(f"[RETRY {attempt}/{max_attempts-1}] gdrive readonly ls hit rate limit; waiting {wait_s}s...", flush=True)
            time.sleep(wait_s)
            continue
        raise RuntimeError(f"gdrive readonly ls failed: {err_msg}")
    raw = res.stdout.strip()
    if not raw:
        return {}
    items = json.loads(raw)
    mapping = {}
    if isinstance(items, dict):
        items = items.get("files") or items.get("items") or []
    for it in items:
        name = it.get("name")
        fid = it.get("id")
        if name and fid and name not in mapping:
            mapping[name] = fid
    return mapping


def sync_files(folder_id: str, filenames: list[str] | None = None) -> list[dict]:
    if filenames:
        local_files = [os.path.join(DIST_DIR, fn) for fn in filenames]
    else:
        local_files = sorted(glob.glob(os.path.join(DIST_DIR, "*.html")))

    local_files = [fp for fp in local_files if os.path.exists(fp)]
    if not local_files:
        raise FileNotFoundError(f"No HTML files found in {DIST_DIR}")

    remote_map = list_remote_files(folder_id)
    results = []

    for idx, fp in enumerate(local_files):
        name = os.path.basename(fp)
        if idx > 0:
            time.sleep(1.5)
        max_attempts = 4
        res = None
        action = "updated" if name in remote_map else "uploaded"
        for attempt in range(1, max_attempts + 1):
            if name in remote_map:
                fid = remote_map[name]
                res = run_gdrive(["mutate", "update", fid, fp])
            else:
                res = run_gdrive(["mutate", "upload", fp, "--parent", folder_id])
            if res.returncode == 0:
                break
            err_msg = (res.stderr or res.stdout or "").strip()
            if ("RATE_LIMIT_EXCEEDED" in err_msg or "rateLimitExceeded" in err_msg or "429" in err_msg) and attempt < max_attempts:
                wait_s = 10 * attempt
                print(f"[RETRY {attempt}/{max_attempts-1}] {name} hit Drive rate limit; waiting {wait_s}s...", flush=True)
                time.sleep(wait_s)
                continue
            print(f"[FAIL] {action} {name}: {err_msg}", file=sys.stderr)
            sys.exit(res.returncode)

        print(f"[OK] {action:8s} {name} ({os.path.getsize(fp):,} bytes) -> {res.stdout.strip()}", flush=True)
        results.append({"name": name, "action": action, "output": res.stdout.strip()})

    return results


def main():
    parser = argparse.ArgumentParser(description="Sync dist/*.html to Google Drive Exam_html folder.")
    parser.add_argument("--folder-id", default=DEFAULT_FOLDER_ID, help="Target Google Drive folder ID")
    parser.add_argument("--files", nargs="*", help="Optional specific filenames in dist/ (e.g. index.html grade1.html)")
    args = parser.parse_args()

    synced = sync_files(args.folder_id, args.files)
    print(f"\nSynced {len(synced)} file(s) to Google Drive folder: https://drive.google.com/drive/folders/{args.folder_id}")


if __name__ == "__main__":
    main()
