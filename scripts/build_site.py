import argparse
import base64
from datetime import datetime
import glob
import io
import json
import os
import re
import subprocess
import sys

WORKSPACE = r"d:\Antigravity_project\alex-gifted-tutor"
DATA_DIR = os.path.join(WORKSPACE, "data")
DIST_DIR = os.path.join(WORKSPACE, "dist")
TEMPLATE_PATH = os.path.join(WORKSPACE, "templates", "app_shell.html")
AVATAR_PATH = os.path.join(WORKSPACE, "assets", "alex_avatar.b64")
QUEUE_PATH = os.path.join(WORKSPACE, "exam_queue.json")
VALIDATOR_SCRIPT = os.path.join(WORKSPACE, "scripts", "validate_bank.py")


def post_build_qa(html_path: str) -> None:
    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    # 1. Zero external img tags
    ext_imgs = re.findall(r'<img[^>]+src=["\']https?://', html, re.I)
    assert not ext_imgs, f"{html_path}: External <img> found: {ext_imgs}"

    # 2. Extract main script
    scripts = re.findall(r"<script>(.*?)</script>", html, re.S)
    assert len(scripts) >= 2, f"{html_path}: Missing inline scripts"
    main_js = scripts[-1]

    # 3. DOM IDs cross-check
    html_ids = set(re.findall(r'\bid=["\']([^"\']+)["\']', html))
    js_ids = set(re.findall(r"getElementById\(['\"]([^'\"]+)['\"]\)", main_js))
    missing_ids = js_ids - html_ids
    assert not missing_ids, f"{html_path}: Missing DOM IDs: {missing_ids}"

    # 4. Event handlers cross-check
    onclick_fns = set(re.findall(r'onclick="([a-zA-Z0-9_]+)\(', html))
    defined_fns = set(re.findall(r"\bfunction\s+([a-zA-Z0-9_]+)\s*\(", main_js))
    missing_fns = onclick_fns - defined_fns
    assert not missing_fns, f"{html_path}: Missing onclick handlers: {missing_fns}"

    # 5. JS delimiter balance check (string/comment aware)
    stack = []
    pairs = {"{": "}", "(": ")", "[": "]"}
    in_str = None
    esc = False
    i = 0
    n = len(main_js)
    while i < n:
        ch = main_js[i]
        nxt = main_js[i + 1] if i + 1 < n else ""
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == in_str:
                in_str = None
            i += 1
            continue
        if ch == "/" and nxt == "/":
            while i < n and main_js[i] != "\n":
                i += 1
            continue
        if ch == "/" and nxt == "*":
            i += 2
            while i + 1 < n and not (main_js[i] == "*" and main_js[i + 1] == "/"):
                i += 1
            i += 2
            continue
        if ch in ("'", '"', "`"):
            in_str = ch
        elif ch in pairs:
            stack.append((ch, i))
        elif ch in pairs.values():
            assert stack and pairs[stack[-1][0]] == ch, f"{html_path}: Mismatched {ch} at {i}"
            stack.pop()
        i += 1
    assert not stack and in_str is None, f"{html_path}: Unclosed JS delimiter"


def load_all_banks():
    lesson_data = {}
    question_bank = {}
    grade_counts = {}

    for fp in sorted(glob.glob(os.path.join(DATA_DIR, "p*", "*.json"))):
        with open(fp, "r", encoding="utf-8") as f:
            d = json.load(f)
        g = int(d["grade"])
        subj = d["subject"]
        key = f"{g}_{subj}"
        qs = d.get("questions", [])
        les = d.get("lessons", [])
        if qs:
            question_bank[key] = qs
        grade_counts[key] = len(qs)
        if les:
            lesson_data.setdefault(subj, {})[str(g)] = les

    return lesson_data, question_bank, grade_counts


def load_grade_targets() -> dict[str, int]:
    if not os.path.exists(QUEUE_PATH):
        return {}
    with open(QUEUE_PATH, "r", encoding="utf-8") as f:
        q = json.load(f)
    return {f"{it['grade']}_{it['subject']}": it.get("target_questions", 100) for it in q.get("items", [])}


def render_html(template: str, avatar_uri: str, default_grade: int, build_mode: str, lesson_data: dict, question_bank: dict, grade_counts: dict, grade_targets: dict) -> str:
    out = template
    out = out.replace("__ALEX_AVATAR__", avatar_uri)
    out = out.replace("__DEFAULT_GRADE__", str(default_grade))
    out = out.replace("__BUILD_MODE__", json.dumps(build_mode))
    out = out.replace("__GRADE_COUNTS__", json.dumps(grade_counts, ensure_ascii=False))
    out = out.replace("__GRADE_TARGETS__", json.dumps(grade_targets, ensure_ascii=False))
    out = out.replace("__LESSON_DATA__", json.dumps(lesson_data, ensure_ascii=False, indent=2))
    out = out.replace("__QUESTION_BANK__", json.dumps(question_bank, ensure_ascii=False, indent=2))
    return out


def write_pwa_assets(avatar_uri: str, dist_dir: str) -> list[str]:
    written = []
    # 1. .nojekyll for GitHub Pages
    nojekyll = os.path.join(dist_dir, ".nojekyll")
    with open(nojekyll, "w", encoding="utf-8") as f:
        f.write("")
    written.append(nojekyll)

    # 2. Generate 192x192 and 512x512 PNG app icons from assets/alex_avatar.b64
    try:
        from PIL import Image
        b64_part = avatar_uri.split(",", 1)[1] if "," in avatar_uri else avatar_uri
        raw = base64.b64decode(b64_part)
        img = Image.open(io.BytesIO(raw)).convert("RGB")
        for sz in (192, 512):
            icon_path = os.path.join(dist_dir, f"icon-{sz}.png")
            img.resize((sz, sz), Image.LANCZOS).save(icon_path, format="PNG", optimize=True)
            written.append(icon_path)
    except Exception as exc:
        print(f"Warning: could not generate PNG icons: {exc}")

    # 3. manifest.webmanifest
    manifest = {
        "name": "Alex Gifted Tutor (ป.1–ป.6)",
        "short_name": "Alex Tutor",
        "description": "เว็บแอปติวสอบ Interactive 9 วิชา ป.1–ป.6 ห้องเรียนพิเศษวิทย์-คณิต สำหรับน้อง Alex",
        "start_url": "./index.html",
        "scope": "./",
        "display": "standalone",
        "background_color": "#f0f9ff",
        "theme_color": "#0284c7",
        "lang": "th",
        "icons": [
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }
    manifest_path = os.path.join(dist_dir, "manifest.webmanifest")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    written.append(manifest_path)

    # 4. Network-first Service Worker (auto-updates exams when online, works offline on iPad!)
    cache_ver = "alex-tutor-" + datetime.now().strftime("%Y%m%d-%H%M%S")
    sw_code = f"""const CACHE_NAME = '{cache_ver}';
const PRECACHE_URLS = [
  './',
  './index.html',
  './grade1.html',
  './grade2.html',
  './grade3.html',
  './grade4.html',
  './grade5.html',
  './grade6.html',
  './manifest.webmanifest',
  './icon-192.png',
  './icon-512.png'
];

self.addEventListener('install', (event) => {{
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE_URLS)).then(() => self.skipWaiting())
  );
}});

self.addEventListener('activate', (event) => {{
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))).then(() => self.clients.claim())
  );
}});

self.addEventListener('fetch', (event) => {{
  if (event.request.method !== 'GET') return;
  event.respondWith(
    fetch(event.request)
      .then((resp) => {{
        if (resp && resp.status === 200) {{
          const copy = resp.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy)).catch(() => {{}});
        }}
        return resp;
      }})
      .catch(() => caches.match(event.request))
  );
}});
"""
    sw_path = os.path.join(dist_dir, "sw.js")
    with open(sw_path, "w", encoding="utf-8") as f:
        f.write(sw_code)
    written.append(sw_path)
    return written


def main():
    parser = argparse.ArgumentParser(description="Build standalone offline HTML site for Alex Gifted Tutor.")
    parser.add_argument("--mode", choices=["split", "single"], default="split", help="split (index + grade1..6) or single (index.html only)")
    parser.add_argument("--skip-validate", action="store_true", help="Skip pre-build validation")
    args = parser.parse_args()

    if not args.skip_validate:
        print("Running pre-build validation...")
        res = subprocess.run([sys.executable, VALIDATOR_SCRIPT, "--all", "--sync-queue"], capture_output=False)
        if res.returncode != 0:
            print("Build aborted due to validation errors.")
            sys.exit(res.returncode)

    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        template = f.read()
    with open(AVATAR_PATH, "r", encoding="utf-8") as f:
        avatar_uri = f.read().strip()

    all_lessons, all_questions, grade_counts = load_all_banks()
    grade_targets = load_grade_targets()
    os.makedirs(DIST_DIR, exist_ok=True)

    built_files = []
    if args.mode == "single":
        html = render_html(template, avatar_uri, 1, "single", all_lessons, all_questions, grade_counts, grade_targets)
        out_path = os.path.join(DIST_DIR, "index.html")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(html)
        post_build_qa(out_path)
        built_files.append(out_path)
    else:
        for grade in range(1, 7):
            g_str = str(grade)
            g_lessons = {}
            for subj, gr_map in all_lessons.items():
                if g_str in gr_map:
                    g_lessons[subj] = {g_str: gr_map[g_str]}
            g_questions = {k: v for k, v in all_questions.items() if k.startswith(f"{grade}_")}
            html = render_html(template, avatar_uri, grade, "split", g_lessons, g_questions, grade_counts, grade_targets)

            targets = [os.path.join(DIST_DIR, f"grade{grade}.html")]
            if grade == 1:
                targets.insert(0, os.path.join(DIST_DIR, "index.html"))
            for out_path in targets:
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(html)
                post_build_qa(out_path)
                built_files.append(out_path)

    pwa_files = write_pwa_assets(avatar_uri, DIST_DIR)
    print("\nBuild & Post-Build QA PASSED:")
    for fp in built_files + pwa_files:
        print(f"  - {os.path.relpath(fp, WORKSPACE)} ({os.path.getsize(fp):,} bytes)")


if __name__ == "__main__":
    main()
