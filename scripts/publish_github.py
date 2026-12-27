import argparse
import subprocess
import sys

WORKSPACE = r"d:\Antigravity_project\alex-gifted-tutor"
WEBAPP_URL = "https://fishermanson.github.io/exam_alex/"


def run_git(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", WORKSPACE, *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def main():
    parser = argparse.ArgumentParser(description="Commit and push updated exam bank (main) & dist/ (gh-pages) to GitHub Pages.")
    parser.add_argument("--message", "-m", default="chore: update exam bank and rebuild web app", help="Git commit message")
    parser.add_argument("--force-pages", action="store_true", help="Always publish dist/ to gh-pages even if no new commit")
    args = parser.parse_args()

    add_res = run_git([
        "add",
        "data",
        "dist",
        "exam_queue.json",
        "templates",
        "scripts",
        "references",
        "SKILL.md",
        "README.md",
        ".gitignore",
        ".antigravityrules",
        "assets",
    ])
    if add_res.returncode != 0:
        print("git add failed:", add_res.stderr, file=sys.stderr)
        sys.exit(add_res.returncode)

    diff_res = run_git(["diff", "--cached", "--quiet"])
    has_changes = diff_res.returncode != 0
    ahead_res = run_git(["rev-list", "--count", "origin/main..main"])
    local_ahead = int((ahead_res.stdout or "0").strip() or "0") if ahead_res.returncode == 0 else 0

    if has_changes:
        commit_res = run_git(["commit", "-m", args.message])
        if commit_res.returncode != 0:
            print("git commit failed:", commit_res.stderr or commit_res.stdout, file=sys.stderr)
            sys.exit(commit_res.returncode)
        print(commit_res.stdout.strip())
        local_ahead += 1

    if local_ahead > 0:
        push_main = run_git(["push", "origin", "main"])
        if push_main.returncode != 0:
            print("git push origin main failed:", push_main.stderr or push_main.stdout, file=sys.stderr)
            sys.exit(push_main.returncode)
        print("Pushed source & data to origin/main")
    elif not args.force_pages:
        print("No changes to commit. Web App is already up to date.")
        return

    # Publish dist/ directly to gh-pages branch (works with standard 'repo' token, no workflow scope required)
    split_res = run_git(["subtree", "split", "--prefix", "dist", "main"])
    if split_res.returncode != 0:
        print("git subtree split failed:", split_res.stderr or split_res.stdout, file=sys.stderr)
        sys.exit(split_res.returncode)
    pages_sha = split_res.stdout.strip().splitlines()[-1].strip()

    push_pages = run_git(["push", "-f", "origin", f"{pages_sha}:refs/heads/gh-pages"])
    if push_pages.returncode != 0:
        print("git push origin gh-pages failed:", push_pages.stderr or push_pages.stdout, file=sys.stderr)
        sys.exit(push_pages.returncode)
    print(f"Published dist/ ({pages_sha[:7]}) to origin/gh-pages!")
    print(f"Live Web App URL: {WEBAPP_URL}")


if __name__ == "__main__":
    main()
