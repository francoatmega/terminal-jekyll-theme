#!/usr/bin/env python3
"""Generate the ASCII art header of every page of a Jekyll site.

Writes a JSON file mapping each page source path (Jekyll's page.path) to its
header art, rendered with the figlet "standard" font. The default layout reads
it from site.data.ascii_headers.

Title of a page, in order: front matter "ascii", front matter "title", the
first Markdown heading, then the site title from _config.yml.
"""

import argparse
import json
import os
import re
import sys
import unicodedata

import pyfiglet

PAGE_EXTENSIONS = (".md", ".markdown", ".html")
SKIP_DIRS = {"node_modules", "vendor", "_site"}
REPLACEMENTS = {
    "—": "-",
    "–": "-",
    "‘": "'",
    "’": "'",
    "“": '"',
    "”": '"',
    "…": "...",
}


def read_front_matter(text):
    """Return (front matter dict of simple key: value lines, body)."""
    match = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", text, re.S)
    if not match:
        return {}, text
    data = {}
    for line in match.group(1).splitlines():
        found = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*?)\s*$", line)
        if found:
            value = found.group(2)
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            data[found.group(1)] = value
    return data, text[match.end():]


def first_heading(body):
    in_fence = False
    lines = body.splitlines()
    for index, line in enumerate(lines):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        atx = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if atx:
            return atx.group(1)
        if index + 1 < len(lines) and line.strip() and re.match(r"^=+\s*$", lines[index + 1]):
            return line.strip()
        html = re.search(r"<h1[^>]*>(.*?)</h1>", line, re.I)
        if html:
            return html.group(1)
    return None


def to_ascii(text):
    """Keep the title 7-bit clean: drop markup, accents and emoji."""
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[*_`]", "", text)
    for char, replacement in REPLACEMENTS.items():
        text = text.replace(char, replacement)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", text).strip()


def render(title, width):
    art = pyfiglet.Figlet(font="standard", width=width).renderText(title.upper())
    lines = [line.rstrip() for line in art.splitlines()]
    while lines and not lines[0]:
        lines.pop(0)
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines)


def site_title(source):
    config = os.path.join(source, "_config.yml")
    if os.path.exists(config):
        with open(config, encoding="utf-8") as handle:
            data, _ = read_front_matter("---\n" + handle.read() + "\n---\n")
        if data.get("title"):
            return data["title"]
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    return repository.split("/")[-1] or os.path.basename(os.path.abspath(source))


def is_page(path, text):
    if path.endswith(".html"):
        return text.startswith("---")
    return True


def collect(source):
    for root, dirs, files in os.walk(source):
        dirs[:] = sorted(
            d for d in dirs if not d.startswith((".", "_")) and d not in SKIP_DIRS
        )
        for name in sorted(files):
            if name.startswith((".", "_")) or not name.lower().endswith(PAGE_EXTENSIONS):
                continue
            full = os.path.join(root, name)
            yield os.path.relpath(full, source).replace(os.sep, "/"), full


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--source", default=".", help="Jekyll source directory")
    parser.add_argument("--output", default="_data/ascii_headers.json")
    parser.add_argument("--width", type=int, default=80, help="max columns before wrapping")
    args = parser.parse_args()

    fallback = site_title(args.source)
    headers = {}
    for rel_path, full in collect(args.source):
        with open(full, encoding="utf-8", errors="replace") as handle:
            text = handle.read()
        if not is_page(rel_path, text):
            continue
        front, body = read_front_matter(text)
        title = front.get("ascii") or front.get("title") or first_heading(body) or fallback
        title = to_ascii(title) or to_ascii(fallback)
        if not title:
            continue
        headers[rel_path] = render(title, args.width)

    output = os.path.join(args.source, args.output)
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    with open(output, "w", encoding="utf-8") as handle:
        json.dump(headers, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(f"ascii headers: {len(headers)} pages -> {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()
