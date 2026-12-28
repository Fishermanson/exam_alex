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

# Detect latest updated item from exam_queue.json (most recent last_updated)
$pyCode = @'
import json
with open(r"d:\Antigravity_project\alex-gifted-tutor\exam_queue.json", encoding="utf-8") as f:
    q = json.load(f)
items = [it for it in q.get("items", []) if it.get("last_updated")]
items.sort(key=lambda x: x.get("last_updated", ""), reverse=True)
if items:
    it = items[0]
    print(json.dumps({
        "id": it["id"],
        "subject": f"{it['subject_th']} ป.{it['grade']}",
        "after": it["current_questions"],
        "target": it["target_questions"],
    }, ensure_ascii=False))
else:
    print("{}")
'@

$infoJson = $pyCode | & $PythonExe - 2>&1

$itemId = ""
$subjectLabel = ""
$afterCount = 0
$targetCount = 100
try {
    $meta = ($infoJson -join "`n") | ConvertFrom-Json
    if ($meta.id) {
        $itemId = $meta.id
        $subjectLabel = $meta.subject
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

Write-Log "Running notify_telegram.py (item=$itemId, after=$afterCount/$targetCount)..."
if ($itemId -and $afterCount -gt 0) {
    $tgOut = & $PythonExe "d:\Antigravity_project\alex-gifted-tutor\scripts\notify_telegram.py" --id $itemId --subject $subjectLabel --after $afterCount --target $targetCount --note "อัปเดตและ Push ขึ้น GitHub Pages + Google Drive อัตโนมัติเรียบร้อย!" 2>&1
} else {
    $tgOut = & $PythonExe "d:\Antigravity_project\alex-gifted-tutor\scripts\notify_telegram.py" --note "อัปเดตและ Push ขึ้น GitHub Pages + Google Drive อัตโนมัติเรียบร้อย!" 2>&1
}
$tgCode = $LASTEXITCODE
$tgOut | ForEach-Object { Write-Log "  [tg] $_" }

Write-Log "=== Finished (pub=$pubCode, tg=$tgCode) ==="
exit $tgCode
