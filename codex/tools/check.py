"""Read-only checks for the BUNKER handoff, using local Git refs only."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = json.loads(Path(__file__).with_name("refs.json").read_text(encoding="utf8"))
LOGS = {
    "design/DECISIONS.md": re.compile(r"^##\s+(ART-\d+)\.\s*(.+)"),
    "claude/DECISIONS_LOG.md": re.compile(r"^\|\s*(A-\d+)\s*\|\s*(.+?)\s*\|"),
    "game/docs/DECISIONS.md": re.compile(r"^\|\s*((?:ST|T)-\d+)\s*\|\s*(.+?)\s*\|"),
}


def git(*args):
    return subprocess.check_output(
        ["git", "--no-optional-locks", *args], cwd=ROOT, encoding="utf8"
    ).strip()


def check_files():
    issues = []
    skills = ROOT / ".agents/skills"
    files = [ROOT / "AGENTS.md", *(ROOT / "codex").rglob("*.md"), *skills.glob("*/SKILL.md")]
    index = (ROOT / "codex/SKILLS.md").read_text(encoding="utf8")
    for legacy in (ROOT / ".claude/skills").glob("*/SKILL.md"):
        dest = skills / ("bunker-" + legacy.parent.name) / "SKILL.md"
        if not dest.exists() or legacy.relative_to(ROOT).as_posix() not in dest.read_text(encoding="utf8"):
            issues.append(f"нет адаптера для {legacy}")
    for file in files:
        text = file.read_text(encoding="utf8")
        if file.name == "SKILL.md" and file.parent.name not in index:
            issues.append(f"нет в каталоге {file}")
        for target in re.findall(r"\]\(([^)]+)\)", text):
            if target.startswith(("http://", "https://", "#")):
                continue
            path = (file.parent / unquote(target.split("#")[0])).resolve()
            if not path.is_relative_to(ROOT) or not path.exists():
                issues.append(f"{file.name} → {target}")
    print(f"Документов {len(files)}, ошибок ссылок и адаптеров {len(issues)}")
    return issues


def paths(verbose):
    """Inventory literal Windows paths without importing production scripts."""
    files = git("ls-files", "-z", "--", "design", "game", "vscode-tasks").strip("\0").split("\0")
    for name in ("Detective-game-BUNKER", "bunker-media"):
        pattern = re.compile(r"[a-z]:[/\\]+projects[/\\]+" + name + r"(?=[/\\]|['" + '"' + r"]|$)", re.I)
        found = []
        for file in files:
            path = ROOT / file
            if path.suffix.lower() not in {".py", ".js", ".ts", ".mjs", ".ps1", ".cmd", ".cjs", ".tsx"}:
                continue
            if path.is_file() and pattern.search(path.read_text(encoding="utf8", errors="replace")):
                found.append(file)
        print(f"Абсолютные пути к {name} в скриптах: {len(found)}. Перед запуском проверь пути записи.")
        if verbose:
            print("\n".join(found))


def decisions(refs):
    issues = []
    variants = defaultdict(lambda: defaultdict(list))
    for ref in refs:
        if not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_./-]*", ref):
            issues.append(f"некорректная ссылка {ref}")
            continue
        try:
            sha = git("rev-parse", "--verify", ref + "^{commit}")
            if ref in SNAPSHOT and not sha.startswith(SNAPSHOT[ref]):
                print(f"{ref} изменился относительно среза, используется {sha[:8]}")
            for path, pattern in LOGS.items():
                titles = set()
                for line in git("show", f"{sha}:{path}").splitlines():
                    match = pattern.match(line)
                    if match:
                        key, title = match.groups()
                        titles.add((key, " ".join(title.split())))
                if not titles:
                    issues.append(f"нет распознанных решений в {ref} {path}")
                for key, title in sorted(titles):
                    variants[key][title].append(ref)
        except subprocess.CalledProcessError:
            issues.append(f"нет локальной ссылки или журнала {ref}")
    print(f"Проверено ссылок {len(refs)}, разных номеров {len(variants)}")
    for key, titles in sorted(variants.items()):
        if len(titles) > 1:
            issues.append(key + "\n" + "\n".join(
                f"  {sources[0]} (+{len(sources)-1}) — {title[:95]}"
                for title, sources in titles.items()))
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decisions", action="store_true")
    parser.add_argument("--paths", action="store_true")
    parser.add_argument("--refs", nargs="+")
    args = parser.parse_args()
    print("Текущая копия", ROOT, git("rev-parse", "--short", "HEAD"))
    print("В PATH:", ", ".join(k for k in ("git", "python", "node", "pnpm", "code", "blender") if shutil.which(k)))
    print("Соседняя bunker-media:", (ROOT.parent / "bunker-media").is_dir())
    issues = check_files()
    paths(args.paths)
    if args.decisions or args.refs:
        issues.extend(decisions(args.refs or ["HEAD", *SNAPSHOT]))
    for issue in issues:
        print("Сверить:", issue)
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
