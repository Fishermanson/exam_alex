import json
import os
import re
import shutil

WORKSPACE = r"d:\Antigravity_project\alex-gifted-tutor"
DIST_INDEX = os.path.join(WORKSPACE, "dist", "index.html")
DATA_DIR = os.path.join(WORKSPACE, "data")
ASSETS_DIR = os.path.join(WORKSPACE, "assets")
QUEUE_PATH = os.path.join(WORKSPACE, "exam_queue.json")
SCRATCH_AVATAR = r"C:\Users\Meduza\.gemini\antigravity\brain\1057dbf9-5467-4167-8fc1-4047cefcbd1a\scratch\alex_avatar_b64.txt"

SUBJECTS = [
    ("math", "คณิตศาสตร์"),
    ("sci", "วิทยาศาสตร์"),
    ("eng", "ภาษาอังกฤษ"),
    ("thai", "ภาษาไทย"),
    ("social", "สังคมศึกษา"),
    ("history", "ประวัติศาสตร์"),
    ("career", "การงานอาชีพ"),
    ("health", "สุขศึกษา"),
    ("chinese", "ภาษาจีน"),
]

SOURCE_HINTS = {
    "math": lambda g: [
        f"Tiktok_Math (ป.{g} curriculum_queue.json)",
        "Asmopss_Asmo (Math ASMO/ASMOPSS)",
        "references/curriculum_p1_p3.md" if g <= 3 else "references/curriculum_p4_p6.md",
    ],
    "sci": lambda g: [
        f"Sciencebysine Google Drive (ป.{g})",
        f"Tiktok_Alex (ป.{g} วิทย์พลังสิบ)",
        "Asmopss_Asmo (STEM/Science)",
    ],
    "eng": lambda g: [
        "Asmopss_Asmo (English & ASMOPSS 300 Vocab)",
        "references/curriculum_p1_p3.md" if g <= 3 else "references/curriculum_p4_p6.md",
    ],
    "thai": lambda g: ["references/curriculum_p1_p3.md" if g <= 3 else "references/curriculum_p4_p6.md", "references/exam_difficulty_blueprint.md"],
    "social": lambda g: ["references/curriculum_p1_p3.md" if g <= 3 else "references/curriculum_p4_p6.md", "references/exam_difficulty_blueprint.md"],
    "history": lambda g: ["references/curriculum_p1_p3.md" if g <= 3 else "references/curriculum_p4_p6.md", "references/exam_difficulty_blueprint.md"],
    "career": lambda g: ["references/curriculum_p1_p3.md" if g <= 3 else "references/curriculum_p4_p6.md", "Bebras Thailand Computational Thinking"],
    "health": lambda g: ["references/curriculum_p1_p3.md" if g <= 3 else "references/curriculum_p4_p6.md", "references/exam_difficulty_blueprint.md"],
    "chinese": lambda g: ["references/curriculum_p1_p3.md" if g <= 3 else "references/curriculum_p4_p6.md", "YCT 1-3 / HSK 1-2 Standard"],
}


def main():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(DATA_DIR, exist_ok=True)

    with open(DIST_INDEX, "r", encoding="utf-8") as f:
        html = f.read()

    # 1. Persist Alex avatar base64 data URI in assets/alex_avatar.b64
    avatar_out = os.path.join(ASSETS_DIR, "alex_avatar.b64")
    if os.path.exists(SCRATCH_AVATAR):
        shutil.copyfile(SCRATCH_AVATAR, avatar_out)
    else:
        m_av = re.search(r'src="(data:image/jpeg;base64,[^"]+)"', html)
        if m_av:
            with open(avatar_out, "w", encoding="utf-8") as f:
                f.write(m_av.group(1))
    print(f"Saved avatar asset: {avatar_out} ({os.path.getsize(avatar_out):,} bytes)")

    # 2. Extract LESSON_DATA and QUESTION_BANK from current dist/index.html
    m_les = re.search(
        r"const LESSON_DATA = (\{.*?\});\s*\n\s*/\* ===",
        html,
        re.S,
    )
    m_qb = re.search(
        r"const QUESTION_BANK = (\{.*?\});\s*\n\s*function getAllQuestionsFor",
        html,
        re.S,
    )
    assert m_les, "Could not extract LESSON_DATA from dist/index.html"
    assert m_qb, "Could not extract QUESTION_BANK from dist/index.html"

    lesson_data = json.loads(m_les.group(1))
    question_bank = json.loads(m_qb.group(1))

    # 3. Write data/p{grade}/{subject}.json for all existing data
    extracted_counts = {}
    keys_seen = set(question_bank.keys())
    for subj, gr_map in lesson_data.items():
        for gr in gr_map.keys():
            keys_seen.add(f"{gr}_{subj}")

    for key in sorted(keys_seen):
        gr_str, subj = key.split("_", 1)
        grade = int(gr_str)
        lessons = lesson_data.get(subj, {}).get(gr_str, [])
        questions = question_bank.get(key, [])
        out_dir = os.path.join(DATA_DIR, f"p{grade}")
        os.makedirs(out_dir, exist_ok=True)
        out_file = os.path.join(out_dir, f"{subj}.json")
        payload = {
            "grade": grade,
            "subject": subj,
            "version": 1,
            "lessons": lessons,
            "questions": questions,
        }
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        extracted_counts[(grade, subj)] = (len(questions), len(lessons))
        print(f"Extracted data/p{grade}/{subj}.json: {len(questions)} questions, {len(lessons)} lessons")

    # 4. Initialize exam_queue.json with all 54 units (P1..P6 x 9 subjects)
    items = []
    for grade in range(1, 7):
        for subj_id, subj_th in SUBJECTS:
            q_cnt, l_cnt = extracted_counts.get((grade, subj_id), (0, 0))
            if q_cnt >= 50:
                status = "done"
            elif q_cnt > 0:
                status = "in_progress"
            else:
                status = "pending"
            items.append(
                {
                    "id": f"P{grade}-{subj_id.upper()}",
                    "grade": grade,
                    "subject": subj_id,
                    "subject_th": subj_th,
                    "data_file": f"data/p{grade}/{subj_id}.json",
                    "target_questions": 50,
                    "current_questions": q_cnt,
                    "current_lessons": l_cnt,
                    "status": status,
                    "source_hints": SOURCE_HINTS[subj_id](grade),
                }
            )

    queue = {
        "project": "alex-gifted-tutor",
        "batch_size": 25,
        "target_per_subject": 50,
        "tier_targets": {"basic": 10, "medium": 15, "hard": 15, "national": 10},
        "build_mode": "split",
        "items": items,
    }
    with open(QUEUE_PATH, "w", encoding="utf-8") as f:
        json.dump(queue, f, ensure_ascii=False, indent=2)
    print(f"Generated {QUEUE_PATH} with {len(items)} queue items (done={sum(1 for x in items if x['status']=='done')}, in_progress={sum(1 for x in items if x['status']=='in_progress')}, pending={sum(1 for x in items if x['status']=='pending')})")


if __name__ == "__main__":
    main()
