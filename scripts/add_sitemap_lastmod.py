#!/usr/bin/env python3
"""Set <lastmod> on every sitemap.xml entry from the date of the last git commit
that touched the page's HTML file. Run from the repository root after changing pages:

    python3 scripts/add_sitemap_lastmod.py
"""
import re
import subprocess
import sys

BASE = "https://www.highlightsmoroccotours.com"


def last_commit_dates():
    """Map each file path to the date (YYYY-MM-DD) of the newest commit that touched it."""
    out = subprocess.run(
        ["git", "log", "--format=@%cs", "--name-only", "--no-renames", "HEAD"],
        capture_output=True, text=True, check=True,
    ).stdout
    dates, current = {}, None
    for line in out.splitlines():
        if line.startswith("@"):
            current = line[1:]
        elif line and line not in dates:
            dates[line] = current
    return dates


def file_for(path):
    path = path.lstrip("/")
    return path + "index.html" if path == "" or path.endswith("/") else path


def main():
    dates = last_commit_dates()
    xml = open("sitemap.xml", encoding="utf-8").read()
    missing = []

    def fix(match):
        block = match.group(0)
        loc = re.search(r"<loc>([^<]+)</loc>", block).group(1)
        date = dates.get(file_for(loc[len(BASE):]))
        if not date:
            missing.append(loc)
            return block
        block = re.sub(r"\s*<lastmod>[^<]*</lastmod>", "", block)
        return re.sub(r"(</loc>)", r"\1\n    <lastmod>%s</lastmod>" % date, block, count=1)

    xml = re.sub(r"<url>.*?</url>", fix, xml, flags=re.S)
    open("sitemap.xml", "w", encoding="utf-8").write(xml)
    if missing:
        sys.exit("No git history for: " + ", ".join(missing))


if __name__ == "__main__":
    main()
