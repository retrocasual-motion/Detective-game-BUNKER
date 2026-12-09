#!/usr/bin/env python3
"""Проверка речи персонажа и текстов дела на признаки ИИ-текста (skill live-speech, БУНКЕР).

Только стандартная библиотека, без сети. Подсказка, не приговор: каждую находку решать глазами.

    python speech_check.py ФАЙЛ|- [--speaker ИМЯ] [--genre] [--before КАНОН]

--speaker  adam|emma|dan|kate|lea|mika|nick|gabriel|richard|psychologist —
           слова, которых этот человек не скажет, и его исключения (кальки у Мики).
--genre    текст без личного голоса (Коннор, бюро, офис, газета, сайт): канцелярит не считается.
--before   исходник (канон): сверка чисел, времён, дат и кодов — что потерялось и что появилось.

Код выхода 0 (находки не ошибка), 2 — ошибка запуска.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

RULES = Path(__file__).with_name("rules.json")
FACT_RE = re.compile(r"\d{1,2}:\d{2}(?::\d{2})?|\d{1,2}\.\d{1,2}\.\d{2,4}|[A-ZА-Я]{1,3}-\d+|\d+(?:[.,]\d+)?")


def read_text(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8")


def compile_list(patterns):
    return [re.compile(p, re.IGNORECASE | re.MULTILINE) for p in patterns]


def scan(text, rules, speaker, genre):
    findings = []  # (line, col, group, title, match, level)
    lines = text.splitlines()
    sp = rules["speakers"].get(speaker or "", {})
    exempt = set(sp.get("exempt_groups", []))
    for key, grp in rules["groups"].items():
        if key in exempt:
            continue
        if genre and grp.get("skip_in_genre"):
            continue
        level = "!"
        if grp.get("mat"):
            level = "i" if (speaker in rules["mat_allowed"] and not genre) else "!"
        for rx in compile_list(grp["patterns"]):
            for n, line in enumerate(lines, 1):
                for m in rx.finditer(line):
                    findings.append((n, m.start() + 1, key, grp["title"], m.group(0).strip(), level))
    for rx in compile_list(sp.get("avoid", [])):
        for n, line in enumerate(lines, 1):
            for m in rx.finditer(line):
                findings.append((n, m.start() + 1, "S", f"не в голосе: {speaker}", m.group(0).strip(), "!"))
    findings.sort()
    return findings


def simile_note(text, rules):
    words = len(re.findall(r"\w+", text))
    count = len(re.findall(rules["simile_words"], text, re.IGNORECASE))
    if words and count * 1000 / words > rules["simile_per_1000_words_max"]:
        return f"«словно/будто»: {count} на {words} слов — проверить, не красивость ли (D)"
    return None


def fact_lock(before, after):
    b = Counter(FACT_RE.findall(before))
    a = Counter(FACT_RE.findall(after))
    lost = b - a
    new = a - b
    return lost, new


def main():
    ap = argparse.ArgumentParser(description="Признаки ИИ-текста в речи персонажей БУНКЕРА")
    ap.add_argument("path", help="файл с текстом или - для stdin")
    ap.add_argument("--speaker")
    ap.add_argument("--genre", action="store_true")
    ap.add_argument("--before")
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    try:
        rules = json.loads(RULES.read_text(encoding="utf-8"))
        text = read_text(args.path)
        before = read_text(args.before) if args.before else None
    except Exception as e:  # noqa: BLE001
        print(f"ошибка: {e}", file=sys.stderr)
        return 2
    if args.speaker and args.speaker not in rules["speakers"]:
        print(f"ошибка: неизвестный --speaker {args.speaker}; есть: {', '.join(rules['speakers'])}", file=sys.stderr)
        return 2

    mode = "жанр" if args.genre else "голос"
    print(f"Режим: {mode}" + (f" · говорит: {args.speaker}" if args.speaker else ""))
    found = scan(text, rules, args.speaker, args.genre)
    if found:
        for n, col, key, title, frag, level in found:
            mark = "ПРОВЕРИТЬ" if level == "!" else "справка"
            print(f"  стр. {n}:{col}  [{key}] {mark}: «{frag}» — {title}")
    else:
        print("  Находок по списку нет. Это не значит, что текст живой: тройки, названные чувства, «теннис» и")
        print("  отсутствие неровности ищутся глазами (references/ai-markers-ru.md, группы B, E, K, L).")
    note = simile_note(text, rules)
    if note:
        print("  " + note)
    if before is not None:
        lost, new = fact_lock(before, text)
        if lost or new:
            print("Сверка чисел, времён, дат, кодов с исходником:")
            for tok, c in sorted(lost.items()):
                print(f"  потерялось: {tok}" + (f" ×{c}" if c > 1 else ""))
            for tok, c in sorted(new.items()):
                print(f"  появилось: {tok}" + (f" ×{c}" if c > 1 else ""))
        else:
            print("Сверка чисел, времён, дат, кодов с исходником: совпадает.")
    groups = Counter(k for _, _, k, _, _, lv in found if lv == "!")
    if groups:
        print("Итого к проверке: " + ", ".join(f"{k} — {v}" for k, v in sorted(groups.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
