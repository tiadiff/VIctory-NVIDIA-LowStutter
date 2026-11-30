#!/usr/bin/env python3
"""Update the Upstream Changelog section at the bottom of README.md."""

import argparse
import datetime
import re
import subprocess
from pathlib import Path

START_MARKER = "<!-- UPSTREAM_CHANGELOG_START -->"
END_MARKER = "<!-- UPSTREAM_CHANGELOG_END -->"
UPSTREAM_URL = "https://github.com/trustno1-coder/VIctory-NVIDIA"


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True, encoding="utf-8", errors="replace").strip()


def build_section(upstream_ref: str, new_count: int, max_entries: int) -> str:
    merged_ref = git("merge-base", "HEAD", upstream_ref)
    upstream_sha = git("rev-parse", "--short", merged_ref)
    now_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    raw_log = git(
        "log",
        "--first-parent",
        f"-n{max_entries}",
        "--no-color",
        "--date=short",
        "--format=%h\t%ad\t%s",
        merged_ref,
    )

    lines = [
        START_MARKER,
        "---",
        "",
        f"## Upstream Changelog ([trustno1-coder/VIctory-NVIDIA]({UPSTREAM_URL}))",
        "",
        (
            f"> Ultimo sync automatico: **{now_utc}** · "
            f"Upstream `main` @ [`{upstream_sha}`]({UPSTREAM_URL}/commit/{upstream_sha}) "
            f"(+{new_count} nuovi commit)\n"
            "> \n"
            "> _Elenco generato dal sync job verificato: include esclusivamente i merge dalla repository ufficiale effettivamente adottati e integrati in questa repo._"
        ),
        "",
    ]

    for entry in raw_log.splitlines():
        parts = entry.split("\t", 2)
        if len(parts) != 3:
            continue
        sha, date_str, subject = parts
        subject = subject.replace("|", "\\|").strip()
        lines.append(f"- [`{sha}`]({UPSTREAM_URL}/commit/{sha}) *({date_str})* — {subject}")

    lines.append("")
    lines.append(END_MARKER)
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream-ref", default="upstream/main")
    parser.add_argument("--new-count", type=int, default=0)
    parser.add_argument("--max-entries", type=int, default=25)
    parser.add_argument("--readme", default="README.md")
    args = parser.parse_args()

    readme_path = Path(args.readme)
    content = readme_path.read_text(encoding="utf-8", errors="replace")
    section = build_section(args.upstream_ref, args.new_count, args.max_entries)

    pattern = re.compile(
        re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
        re.DOTALL,
    )
    if pattern.search(content):
        updated = pattern.sub(section, content, count=1)
    else:
        updated = content.rstrip() + "\n\n" + section + "\n"

    readme_path.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
