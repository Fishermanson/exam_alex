$WorkDir = "d:\Antigravity_project\alex-gifted-tutor"
$LogFile = Join-Path $WorkDir "auto_publish.log"
$PythonExe = "python"

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"

function Write-Log($msg) {
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $LogFile -Value "[$ts] $msg" -Encoding UTF8
}

Set-Location $WorkDir
Write-Log "=== Checking for uncommitted exam updates ==="

$status = git status --porcelain -- data dist exam_queue.json 2>&1
if (-not $status) {
    Write-Log "No new changes detected in data/dist/exam_queue.json. Skipping."
    exit 0
}

Write-Log "Changes detected:"
$status | ForEach-Object { Write-Log "  $_" }

# Detect latest updated item from git diff on data/ + exam_queue.json (including real before count from HEAD)
$pyCode = @'
import json
import subprocess

WORK_DIR = r"d:\Antigravity_project\alex-gifted-tutor"
with open(WORK_DIR + r"\exam_queue.json", encoding="utf-8") as f:
    q = json.load(f)

old_counts = {}
try:
    head_raw = subprocess.check_output(
        ["git", "-C", WORK_DIR, "show", "HEAD:exam_queue.json"],
        stderr=subprocess.DEVNULL,
    ).decode("utf-8")
    for old_it in json.loads(head_raw).get("items", []):
        old_counts[old_it["id"]] = old_it.get("current_questions", 0)
except Exception:
    pass

changed_data_files = set()
try:
    st_raw = subprocess.check_output(
        ["git", "-C", WORK_DIR, "status", "--porcelain", "--", "data"],
        stderr=subprocess.DEVNULL,
    ).decode("utf-8")
    for line in st_raw.splitlines():
        if len(line) > 3:
            p = line[3:].strip().strip('"').replace("\\", "/")
            if " -> " in p:
                p = p.split(" -> ", 1)[1]
            changed_data_files.add(p)
except Exception:
    pass

items = q.get("items", [])
candidates = [
    (idx, it)
    for idx, it in enumerate(items)
    if it.get("data_file", "").replace("\\", "/") in changed_data_files
    or it.get("current_questions", 0) != old_counts.get(it["id"], 0)
]
if not candidates:
    candidates = [(idx, it) for idx, it in enumerate(items) if it.get("last_updated")]

candidates.sort(
    key=lambda pair: (
        1 if pair[1].get("current_questions", 0) > old_counts.get(pair[1]["id"], 0) else 0,
        pair[1].get("last_updated", ""),
        pair[0],
    ),
    reverse=True,
)
if candidates:
    it = candidates[0][1]
    print(json.dumps({
        "id": it["id"],
        "subject": f"{it['subject_th']} ป.{it['grade']}",
        "before": old_counts.get(it["id"], 0),
        "after": it["current_questions"],
        "target": it["target_questions"],
    }, ensure_ascii=False))
else:
    print("{}")
'@

$infoJson = $pyCode | & $PythonExe - 2>&1

$itemId = ""
$subjectLabel = ""
$beforeCount = 0
$afterCount = 0
$targetCount = 100
try {
    $meta = ($infoJson -join "`n") | ConvertFrom-Json
    if ($meta.id) {
        $itemId = $meta.id
        $subjectLabel = $meta.subject
        $beforeCount = [int]$meta.before
        $afterCount = [int]$meta.after
        $targetCount = [int]$meta.target
    }
} catch {
    Write-Log "Warning: could not parse latest queue metadata: $infoJson"
}

$commitMsg = if ($itemId) { "feat(exam): auto-publish $itemId ($afterCount/$targetCount)" } else { "feat(exam): auto-publish latest exam batch" }

Write-Log "Running publish_github.py --message '$commitMsg'..."
$pubOut = & $PythonExe "d:\Antigravity_project\alex-gifted-tutor\scripts\publish_github.py" --message $commitMsg 2>&1
$pubCode = $LASTEXITCODE
$pubOut | ForEach-Object { Write-Log "  [pub] $_" }

if ($pubCode -ne 0) {
    Write-Log "ERROR: publish_github.py exited with code $pubCode"
    exit $pubCode
}

Write-Log "Running notify_telegram.py (item=$itemId, before=$beforeCount, after=$afterCount/$targetCount)..."
if ($itemId -and $afterCount -gt 0) {
    $tgOut = & $PythonExe "d:\Antigravity_project\alex-gifted-tutor\scripts\notify_telegram.py" --id $itemId --subject $subjectLabel --before $beforeCount --after $afterCount --target $targetCount --note "อัปเดตและ Push ขึ้น GitHub Pages + Google Drive อัตโนมัติเรียบร้อย!" 2>&1
} else {
    $tgOut = & $PythonExe "d:\Antigravity_project\alex-gifted-tutor\scripts\notify_telegram.py" --note "อัปเดตและ Push ขึ้น GitHub Pages + Google Drive อัตโนมัติเรียบร้อย!" 2>&1
}
$tgCode = $LASTEXITCODE
$tgOut | ForEach-Object { Write-Log "  [tg] $_" }

Write-Log "=== Finished (pub=$pubCode, tg=$tgCode) ==="
exit $tgCode
