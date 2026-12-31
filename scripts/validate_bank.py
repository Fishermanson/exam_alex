import argparse
import collections
from datetime import datetime
import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

WORKSPACE = r"d:\Antigravity_project\alex-gifted-tutor"
DATA_DIR = os.path.join(WORKSPACE, "data")
QUEUE_PATH = os.path.join(WORKSPACE, "exam_queue.json")

VALID_TIERS = {
    "basic": "พื้นฐาน",
    "medium": "ปานกลาง",
    "hard": "ยากมาก",
    "national": "แข่งขันระดับประเทศ",
}
TIER_QUOTAS_50 = {"basic": 10, "medium": 15, "hard": 15, "national": 10}
TIER_QUOTAS_100 = {"basic": 20, "medium": 30, "hard": 30, "national": 20}


def load_queue_targets() -> dict[tuple[int, str], dict]:
    if not os.path.exists(QUEUE_PATH):
        return {}
    with open(QUEUE_PATH, "r", encoding="utf-8") as f:
        q = json.load(f)
    return {(it["grade"], it["subject"]): it for it in q.get("items", [])}


def validate_svg(svg_str: str, ctx: str, errors: list[str]) -> None:
    if not isinstance(svg_str, str) or not svg_str.strip():
        errors.append(f"{ctx}: SVG must be a non-empty string or null")
        return
    if re.search(r"<img[^>]+src=[\"']https?://", svg_str, re.I):
        errors.append(f"{ctx}: External <img> URL forbidden inside SVG")
    try:
        root = ET.fromstring(svg_str.strip())
        if not root.attrib.get("viewBox"):
            errors.append(f"{ctx}: SVG missing viewBox attribute")
    except Exception as exc:
        errors.append(f"{ctx}: Invalid SVG XML -> {exc}")


def rebalance_answers(questions: list[dict]) -> bool:
    changed = False
    for idx, q in enumerate(questions):
        target_pos = (idx * 3 + 1) % 4
        cur_pos = q["answer"]
        if cur_pos != target_pos:
            opts = list(q["options"])
            opts[cur_pos], opts[target_pos] = opts[target_pos], opts[cur_pos]
            q["options"] = opts
            q["answer"] = target_pos
            changed = True
    return changed


def validate_file(filepath: str, rebalance: bool = False) -> tuple[list[str], dict]:
    errors: list[str] = []
    rel = os.path.relpath(filepath, WORKSPACE)
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as exc:
        return [f"{rel}: Invalid JSON -> {exc}"], {}

    for key in ("grade", "subject", "lessons", "questions"):
        if key not in data:
            errors.append(f"{rel}: Missing top-level key '{key}'")
    if errors:
        return errors, {}

    lessons = data["lessons"]
    questions = data["questions"]

    # Validate lessons
    for i, les in enumerate(lessons, start=1):
        ctx = f"{rel} lesson[{i}]"
        for k in ("id", "title", "desc", "points"):
            if k not in les:
                errors.append(f"{ctx}: Missing '{k}'")
        if les.get("svg"):
            validate_svg(les["svg"], ctx, errors)
        if not isinstance(les.get("points"), list) or len(les["points"]) == 0:
            errors.append(f"{ctx}: 'points' must be non-empty list")

    # Validate questions
    seen_q_texts = set()
    tier_counts = collections.Counter()
    svg_count = 0
    for idx, q in enumerate(questions, start=1):
        ctx = f"{rel} Q{idx}"
        for k in ("id", "tier", "tierLabel", "topic", "q", "options", "answer", "steps", "trap"):
            if k not in q:
                errors.append(f"{ctx}: Missing key '{k}'")
        if q.get("id") != idx:
            errors.append(f"{ctx}: Expected sequential id={idx}, got {q.get('id')}")
        tier = q.get("tier")
        if tier not in VALID_TIERS:
            errors.append(f"{ctx}: Invalid tier '{tier}'")
        else:
            tier_counts[tier] += 1

        q_text = str(q.get("q", "")).strip()
        if len(q_text) < 8:
            errors.append(f"{ctx}: Question text too short")
        if re.search(r"<img[^>]+src=[\"']https?://", q_text, re.I):
            errors.append(f"{ctx}: External image URL in question text")
        norm_q = re.sub(r"\s+", " ", q_text).lower()
        if norm_q in seen_q_texts:
            errors.append(f"{ctx}: Duplicate question text detected")
        seen_q_texts.add(norm_q)

        opts = q.get("options")
        if not isinstance(opts, list) or len(opts) != 4:
            errors.append(f"{ctx}: Must have exactly 4 options")
        else:
            cleaned = [str(o).strip() for o in opts]
            if any(not o for o in cleaned):
                errors.append(f"{ctx}: Empty option string")
            if len(set(cleaned)) != 4:
                errors.append(f"{ctx}: Duplicate options -> {opts}")

        ans = q.get("answer")
        if not isinstance(ans, int) or not (0 <= ans <= 3):
            errors.append(f"{ctx}: 'answer' must be int 0..3, got {ans}")

        steps = q.get("steps")
        if not isinstance(steps, list) or len(steps) < 1:
            errors.append(f"{ctx}: 'steps' must be non-empty list")

        trap = str(q.get("trap", "")).strip()
        if len(trap) < 5:
            errors.append(f"{ctx}: 'trap' note too short")

        if q.get("svg"):
            svg_count += 1
            validate_svg(q["svg"], ctx, errors)

    # Check 4-tier quota dynamically using exam_queue.json target (supports 100, 125, 150+ for Math & Science)
    q_targets = load_queue_targets()
    meta = q_targets.get((data["grade"], data["subject"]), {})
    target_q = meta.get("target_questions", 100)
    tier_targets = meta.get("tier_targets", TIER_QUOTAS_100)

    if len(questions) >= target_q:
        for t_key, min_req in tier_targets.items():
            if tier_counts[t_key] < min_req:
                errors.append(
                    f"{rel}: Tier '{t_key}' has {tier_counts[t_key]}, expected >= {min_req} for {target_q}+ question bank"
                )
    elif len(questions) == 50:
        for t_key, min_req in TIER_QUOTAS_50.items():
            if tier_counts[t_key] < min_req:
                errors.append(
                    f"{rel}: Tier '{t_key}' has {tier_counts[t_key]}, expected >= {min_req} for 50-question checkpoint"
                )

    if not errors and rebalance and len(questions) >= 4:
        if rebalance_answers(questions):
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

    ans_dist = dict(collections.Counter(q["answer"] for q in questions)) if not errors else {}
    stats = {
        "grade": data["grade"],
        "subject": data["subject"],
        "questions": len(questions),
        "lessons": len(lessons),
        "svgs": svg_count,
        "tiers": dict(tier_counts),
        "answers": ans_dist,
    }
    return errors, stats


def sync_queue(all_stats: dict[tuple[int, str], dict]) -> None:
    if not os.path.exists(QUEUE_PATH):
        return
    with open(QUEUE_PATH, "r", encoding="utf-8") as f:
        queue = json.load(f)
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    any_changed = False
    for item in queue.get("items", []):
        key = (item["grade"], item["subject"])
        st = all_stats.get(key)
        if st:
            if st["questions"] >= item.get("target_questions", 100):
                new_status = "done"
            elif st["questions"] > 0:
                new_status = "in_progress"
            else:
                new_status = "pending"
            changed = (
                item.get("current_questions") != st["questions"]
                or item.get("current_lessons") != st["lessons"]
                or item.get("tier_counts") != st["tiers"]
                or item.get("status") != new_status
            )
            if changed or not item.get("last_updated"):
                item["current_questions"] = st["questions"]
                item["current_lessons"] = st["lessons"]
                item["tier_counts"] = st["tiers"]
                item["status"] = new_status
                item["last_updated"] = now_iso
                any_changed = True
    if any_changed:
        with open(QUEUE_PATH, "w", encoding="utf-8") as f:
            json.dump(queue, f, ensure_ascii=False, indent=2)
        print(f"Synced {QUEUE_PATH} ({now_iso})")
    else:
        print(f"Queue already in sync ({QUEUE_PATH})")


def main():
    parser = argparse.ArgumentParser(description="Validate Alex Gifted Tutor JSON exam banks.")
    parser.add_argument("--all", action="store_true", help="Validate all files in data/")
    parser.add_argument("--grade", type=int, help="Filter by grade (1-6)")
    parser.add_argument("--subject", type=str, help="Filter by subject id (e.g. math, sci)")
    parser.add_argument("--rebalance", action="store_true", help="Deterministically balance answer positions (0..3)")
    parser.add_argument("--sync-queue", action="store_true", help="Sync counts and status to exam_queue.json")
    args = parser.parse_args()

    if args.grade and args.subject:
        files = [os.path.join(DATA_DIR, f"p{args.grade}", f"{args.subject}.json")]
    elif args.grade:
        files = sorted(glob.glob(os.path.join(DATA_DIR, f"p{args.grade}", "*.json")))
    else:
        files = sorted(glob.glob(os.path.join(DATA_DIR, "p*", "*.json")))

    if not files:
        print("No data JSON files found to validate.")
        sys.exit(1)

    total_errors = 0
    all_stats = {}
    for fp in files:
        if not os.path.exists(fp):
            print(f"[FAIL] File not found: {fp}")
            total_errors += 1
            continue
        errs, st = validate_file(fp, rebalance=args.rebalance)
        rel = os.path.relpath(fp, WORKSPACE)
        if errs:
            total_errors += len(errs)
            print(f"[FAIL] {rel} ({len(errs)} error(s)):")
            for e in errs:
                print(f"   - {e}")
        else:
            all_stats[(st["grade"], st["subject"])] = st
            print(
                f"[PASS] {rel}: {st['questions']} Qs, {st['lessons']} lessons, "
                f"SVGs={st['svgs']}/{st['questions']}, Tiers={st['tiers']}, Ans={st['answers']}"
            )

    if total_errors > 0:
        print(f"\nValidation FAILED with {total_errors} error(s).")
        sys.exit(1)

    if args.sync_queue:
        sync_queue(all_stats)
    print(f"\nValidation PASSED across {len(files)} file(s).")


if __name__ == "__main__":
    main()
