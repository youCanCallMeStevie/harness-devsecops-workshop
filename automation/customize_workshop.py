#!/usr/bin/env python3
"""Customize a workshop branch for a prospect using only the Python standard library."""

import argparse
import html
import json
from pathlib import Path
import re
import subprocess
import unicodedata


README_FIELDS = {
    "Repository Name": ("git_connector", 1),
    "Repository": ("git_connector", 1),
    "Docker Connector": ("docker_connector", 1),
    "Docker Registry Connector": ("docker_connector", 1),
    "Docker Repository": ("docker_repository", 1),
    "Image Path": ("docker_repository", 1),
    "Branch Name": ("branch", 5),
    "Branch": ("branch", 1),
}


def slugify(value):
    ascii_value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_value.lower()).strip("-")
    if not slug:
        raise ValueError("Prospect name must contain at least one letter or number")
    return slug


def validate(args):
    args.prospect = args.prospect.strip()
    args.docker_repository = args.docker_repository.strip()
    args.git_connector = args.git_connector.strip()
    args.docker_connector = args.docker_connector.strip()
    args.branch = (args.branch or f"prospect/{slugify(args.prospect)}").strip()
    args.logo_url = args.logo_url.strip() if args.logo_url else None

    if not args.prospect or len(args.prospect) > 100 or re.search(r"[\r\n]", args.prospect):
        raise ValueError("Prospect name must be between 1 and 100 characters on one line")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*/[A-Za-z0-9][A-Za-z0-9._-]*", args.docker_repository):
        raise ValueError("Docker repository must use the namespace/repository format without a tag")
    for label, value in (("Git", args.git_connector), ("Docker", args.docker_connector)):
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", value):
            raise ValueError(f"{label} connector must be a valid Harness identifier")
    result = subprocess.run(
        ["git", "check-ref-format", "--branch", args.branch],
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise ValueError(f"Invalid Git branch name: {args.branch}")
    if args.logo_url:
        from urllib.parse import urlparse

        parsed = urlparse(args.logo_url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError("Logo URL must be an absolute HTTP or HTTPS URL")


def replace_markdown_field(content, field, value, expected_count):
    lines = content.splitlines(keepends=True)
    replacements = 0
    for index, line in enumerate(lines):
        if not line.startswith("|"):
            continue
        cells = line.split("|")
        if len(cells) < 4 or cells[1].strip() != field:
            continue
        raw_value = cells[2]
        leading = raw_value[: len(raw_value) - len(raw_value.lstrip())]
        trailing = raw_value[len(raw_value.rstrip()) :]
        if "<pre>" in raw_value:
            cells[2] = f"{leading}<pre>`{value}`</pre>{trailing}"
        else:
            cells[2] = f"{leading}{value}{trailing}"
        lines[index] = "|".join(cells)
        replacements += 1
    if replacements != expected_count:
        raise ValueError(
            f"Expected {expected_count} README entries for {field!r}, found {replacements}; "
            "the upstream workshop format may have changed"
        )
    return "".join(lines)


def replace_once(content, pattern, replacement, label):
    updated, count = re.subn(pattern, replacement, content, count=1, flags=re.DOTALL)
    if count != 1:
        raise ValueError(f"Could not find the expected {label}")
    return updated


def parse_lab_callouts(content):
    headings = list(re.finditer(r"(?m)^## Lab ([1-9][0-9]*)\s*$", content))
    if not headings:
        raise ValueError("Lab callouts must contain at least one '## Lab <number>' heading")
    callouts = {}
    for index, heading in enumerate(headings):
        lab = int(heading.group(1))
        if lab in callouts:
            raise ValueError(f"Duplicate callout for Lab {lab}")
        end = headings[index + 1].start() if index + 1 < len(headings) else len(content)
        callout = content[heading.end() : end].strip()
        if not callout:
            raise ValueError(f"Callout for Lab {lab} must not be empty")
        callouts[lab] = callout
    return callouts


def customize(args):
    validate(args)
    root = args.repo_root.resolve()
    paths = {
        "readme": root / "README.md",
        "home": root / "frontend-app/harness-webapp/src/app/home/home.component.ts",
        "index": root / "frontend-app/harness-webapp/src/index.html",
        "sidebar": root / "frontend-app/harness-webapp/src/app/side-bar/side-bar.component.html",
    }
    contents = {name: path.read_text(encoding="utf-8") for name, path in paths.items()}
    evaluation = ""
    if args.evaluation_guide:
        evaluation_path = args.evaluation_guide
        if not evaluation_path.is_absolute():
            evaluation_path = root / evaluation_path
        evaluation = evaluation_path.read_text(encoding="utf-8").strip()
        if not evaluation:
            raise ValueError("Evaluation guide must not be empty")
    lab_callouts = {}
    if args.lab_callouts:
        callouts_path = args.lab_callouts
        if not callouts_path.is_absolute():
            callouts_path = root / callouts_path
        lab_callouts = parse_lab_callouts(callouts_path.read_text(encoding="utf-8"))

    readme = contents["readme"]
    for name in ("customization", "evaluation"):
        if f"<!-- prospect-{name} -->" in readme:
            readme = replace_once(
                readme,
                rf"<!-- prospect-{name} -->.*?<!-- /prospect-{name} -->\n\n",
                lambda _: "",
                f"prospect {name} section",
            )
    readme = re.sub(
        r"<!-- prospect-lab-([0-9]+) -->.*?<!-- /prospect-lab-\1 -->\n\n",
        "",
        readme,
        flags=re.DOTALL,
    )
    if "<!-- prospect-lab-" in readme:
        raise ValueError("Could not parse an existing prospect lab callout")
    for field, (argument, expected_count) in README_FIELDS.items():
        readme = replace_markdown_field(readme, field, getattr(args, argument), expected_count)

    banner = (
        "<!-- prospect-customization -->\n"
        f"# {args.prospect} | Harness DevSecOps Workshop\n\n"
        f"Use the `{args.branch}` branch wherever this lab asks for a Git branch.\n\n"
        "---\n"
        "<!-- /prospect-customization -->\n\n"
    )
    evaluation_banner = ""
    if evaluation:
        evaluation_banner = f"<!-- prospect-evaluation -->\n{evaluation}\n<!-- /prospect-evaluation -->\n\n"
    for lab, callout in lab_callouts.items():
        block = f"<!-- prospect-lab-{lab} -->\n{callout}\n<!-- /prospect-lab-{lab} -->\n"
        readme = replace_once(
            readme,
            rf"## Lab {lab}:[^\n]+\n",
            lambda match, block=block: f"{match.group(0)}\n{block}",
            f"Lab {lab} heading",
        )
    contents["readme"] = banner + evaluation_banner + readme

    title = f"{args.prospect} | Harness DevSecOps Workshop"
    contents["home"] = replace_once(
        contents["home"],
        r'serviceName\s*=\s*"(?:\\.|[^"\\])*"',
        lambda _: f"serviceName= {json.dumps(title, ensure_ascii=False)}",
        "home component service name",
    )
    contents["index"] = replace_once(
        contents["index"],
        r"<title>.*?</title>",
        lambda _: f"<title>{html.escape(title, quote=True)}</title>",
        "HTML title",
    )
    if args.logo_url:
        contents["sidebar"] = replace_once(
            contents["sidebar"],
            r'(<img src=")[^"]*(" loading="lazy" alt=")[^"]*(" class="navbar_logo")[^>]*>',
            lambda match: (
                f"{match.group(1)}{html.escape(args.logo_url, quote=True)}"
                f"{match.group(2)}{html.escape(args.prospect, quote=True)} logo{match.group(3)}"
                ' style="height: 48px; width: auto; max-width: 240px; object-fit: contain;">'
            ),
            "navigation logo",
        )

    for name, path in paths.items():
        path.write_text(contents[name], encoding="utf-8")

    print(f"Customized workshop for {args.prospect}")
    print(f"Branch: {args.branch}")
    print(f"Docker repository: {args.docker_repository}")
    print(f"Git connector: {args.git_connector}")
    print(f"Docker connector: {args.docker_connector}")
    if evaluation:
        print(f"Evaluation guide: {args.evaluation_guide}")
    if lab_callouts:
        print(f"Lab callouts: {args.lab_callouts} ({len(lab_callouts)} labs)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prospect", required=True, help="Prospect display name")
    parser.add_argument("--branch", help="Git branch (default: prospect/<prospect-slug>)")
    parser.add_argument("--docker-repository", required=True, help="Docker image namespace/repository")
    parser.add_argument("--git-connector", default="harness-devsecops", help="Harness Git connector identifier")
    parser.add_argument("--docker-connector", default="dockerhub", help="Harness Docker connector identifier")
    parser.add_argument("--logo-url", help="Optional HTTP(S) URL for the navigation logo")
    parser.add_argument(
        "--evaluation-guide",
        type=Path,
        help="Optional Markdown file mapping the workshop to prospect success criteria",
    )
    parser.add_argument(
        "--lab-callouts",
        type=Path,
        help="Optional Markdown file with '## Lab <number>' success-criteria callouts",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help=argparse.SUPPRESS,
    )
    args = parser.parse_args()
    try:
        customize(args)
    except (OSError, ValueError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
