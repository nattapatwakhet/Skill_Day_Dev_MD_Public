#!/usr/bin/env python3
"""Find near-verbatim duplicate content across skill/day_dev markdown files.

Not run as part of validate_brain.sh (slower, and needs a human to judge each
hit — some cross-file matches are *intentional* shared boilerplate, e.g. the
templated "มาจาก code_skill.md ... ก่อนเสมอ" opening lines every sibling
domain file repeats on purpose). Run this occasionally after a big skill
edit/reorg to catch the OTHER kind: a rule or gotcha pasted into two files
instead of living once with a link from the other (violates this skill set's
own "one topic, one file" rule — see skill_maintenance_skill.md rule 1).

Usage:
    python3 scripts/find_duplicate_content.py [--shingle N] [--min-hits N]

Real example this caught before it was scripted (2026-09-03, found by manual
full-file agent review, not yet by this tool at the time): the same Premiere
overlay-sizing / caption-bug / Retina-scale gotchas were stated near-verbatim
in both video_skill.md and premiere_mcp_video_skill.md; and the same
"สไลด์" formatting rules were stated in both report_skill.md and
work_summary_skill.md. This script's job is to make catches like those
routine instead of requiring another expensive full-file agent read.
"""
import argparse
import glob
import re
from collections import defaultdict
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
BRAIN_ROOT = SCRIPT_DIR.parent


def load_files():
    files = sorted(
        glob.glob(str(BRAIN_ROOT / "*.md"))
        + glob.glob(str(BRAIN_ROOT / "references" / "*.md"))
    )
    return files


def words_of(path):
    text = Path(path).read_text(encoding="utf-8")
    # strip fenced code blocks so shared code examples don't count as prose duplication
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.findall(r"\S+", text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shingle", type=int, default=12, help="window size in words (default 12)")
    parser.add_argument("--min-hits", type=int, default=1, help="minimum matching windows to report a file pair")
    args = parser.parse_args()

    files = load_files()
    file_words = {f: words_of(f) for f in files}

    shingle_map = defaultdict(set)  # shingle -> set of files it appears in
    for f, words in file_words.items():
        for i in range(len(words) - args.shingle + 1):
            shingle_map[tuple(words[i : i + args.shingle])].add(f)

    pair_hits = defaultdict(list)
    for shingle, in_files in shingle_map.items():
        if len(in_files) < 2:
            continue
        ordered = sorted(in_files)
        for a in range(len(ordered)):
            for b in range(a + 1, len(ordered)):
                pair_hits[(ordered[a], ordered[b])].append(" ".join(shingle))

    root_str = str(BRAIN_ROOT) + "/"
    if not pair_hits:
        print(f"No cross-file matches of {args.shingle}+ consecutive words. Clean.")
        return

    for (fa, fb), shingles in sorted(pair_hits.items(), key=lambda kv: -len(kv[1])):
        if len(shingles) < args.min_hits:
            continue
        print(f"\n=== {fa.replace(root_str, '')}  <->  {fb.replace(root_str, '')}  ({len(shingles)} matching {args.shingle}-word windows) ===")
        for s in shingles[:5]:
            print("  ", s[:200])
    print(
        "\nJudge each hit yourself: a short shared template line (e.g. a standard "
        "'มาจาก ... ก่อนเสมอ' opening) is fine; a real rule/gotcha/example restated "
        "in two files is the bug — move it to one source of truth and link the other."
    )


if __name__ == "__main__":
    main()
