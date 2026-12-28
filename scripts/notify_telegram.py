import argparse
from datetime import datetime
import json
import os
import sys
import urllib.request

WORKSPACE = r"d:\Antigravity_project\alex-gifted-tutor"
QUEUE_PATH = os.path.join(WORKSPACE, "exam_queue.json")
DEFAULT_DRIVE_URL = "https://drive.google.com/drive/folders/1ozxWRhPY3mZcpSrUUyPHY0xPJEzAuRmH"
DEFAULT_WEBAPP_URL = "https://fishermanson.github.io/exam_alex/"


def _load_dotenv() -> None:
    for env_path in (
        os.path.join(WORKSPACE, ".env"),
        r"d:\Antigravity_project\Asmopss_Asmo\.env",
    ):
        if not os.path.exists(env_path):
            continue
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip())
        except Exception:
            pass


def load_queue_summary() -> dict:
    with open(QUEUE_PATH, "r", encoding="utf-8") as f:
        q = json.load(f)
    items = q.get("items", [])
    total_target = sum(it.get("target_questions", 100) for it in items)
    total_current = sum(it.get("current_questions", 0) for it in items)
    done_sets = sum(1 for it in items if it.get("status") == "done")
    in_prog = sum(1 for it in items if it.get("status") == "in_progress")
    by_grade = {}
    for it in items:
        g = it["grade"]
        by_grade.setdefault(g, {"cur": 0, "tgt": 0})
        by_grade[g]["cur"] += it.get("current_questions", 0)
        by_grade[g]["tgt"] += it.get("target_questions", 100)
    return {
        "total_sets": len(items),
        "done_sets": done_sets,
        "in_progress_sets": in_prog,
        "total_current": total_current,
        "total_target": total_target,
        "by_grade": by_grade,
    }


def send_telegram_message(text: str) -> dict:
    _load_dotenv()
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        raise ValueError("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID in environment or .env")

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps(
        {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Send Telegram update for Alex Gifted Exam Builder.")
    parser.add_argument("--id", default="", help="Updated queue item ID (e.g. P1-SCI)")
    parser.add_argument("--subject", default="", help="Subject name in Thai (e.g. วิทยาศาสตร์ ป.1)")
    parser.add_argument("--before", type=int, default=0, help="Question count before run")
    parser.add_argument("--after", type=int, default=0, help="Question count after run")
    parser.add_argument("--target", type=int, default=0, help="Target question count (auto-read from exam_queue.json if 0)")
    parser.add_argument("--drive", default=DEFAULT_DRIVE_URL, help="Google Drive folder URL")
    parser.add_argument("--note", default="", help="Optional extra status note")
    args = parser.parse_args()

    summary = load_queue_summary()
    if args.target <= 0 and args.id:
        with open(QUEUE_PATH, "r", encoding="utf-8") as f:
            q_raw = json.load(f)
        match = next((it for it in q_raw.get("items", []) if it.get("id") == args.id), None)
        args.target = match.get("target_questions", 100) if match else 100
    elif args.target <= 0:
        args.target = 100
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    pct = (summary["total_current"] / summary["total_target"] * 100) if summary["total_target"] else 0.0

    lines = ["✅ <b>Alex Gifted Tutor — อัปเดตคลังข้อสอบอัตโนมัติสำเร็จ!</b>"]
    if args.id or args.subject:
        label = f"{args.id} ({args.subject})" if args.id and args.subject else (args.id or args.subject)
        lines.append(f"📚 <b>ชุดที่อัปเดต:</b> {label}")
    if args.after > 0:
        lines.append(f"📝 <b>จำนวนข้อชุดนี้:</b> {args.before} ➔ <b>{args.after} / {args.target} ข้อ</b>")
    if args.note:
        lines.append(f"💡 <b>หมายเหตุ:</b> {args.note}")

    lines.append(
        f"📊 <b>ความคืบหน้ารวม (ป.1–ป.6):</b> {summary['total_current']:,} / {summary['total_target']:,} ข้อ ({pct:.1f}%) "
        f"• ครบ 100 ข้อแล้ว {summary['done_sets']}/{summary['total_sets']} ชุด"
    )
    grade_parts = [f"ป.{g}: {st['cur']}/{st['tgt']}" for g, st in sorted(summary["by_grade"].items())]
    lines.append("🏫 <b>แยกรายชั้น:</b> " + " | ".join(grade_parts))
    lines.append(f"🕒 <b>เวลา:</b> {now}")
    lines.append(f'🌐 <b>เปิดเล่นบน iPad (Web App):</b> <a href="{DEFAULT_WEBAPP_URL}">Alex Gifted Tutor</a>')
    lines.append(f'🔗 <b>ไฟล์สำรอง (Google Drive):</b> <a href="{args.drive}">เปิดโฟลเดอร์ Exam_html</a>')

    res = send_telegram_message("\n".join(lines))
    if not res.get("ok"):
        print("Telegram send failed:", res, file=sys.stderr)
        sys.exit(1)
    print("ส่งแจ้งเตือน Telegram สำเร็จ (ok=True)")


if __name__ == "__main__":
    main()
