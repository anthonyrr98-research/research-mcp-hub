#!/usr/bin/env python3
"""Render the README catalog tables from catalog/servers.toml."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from .catalog_common import (
        CATALOG_PATH,
        CATEGORY_DESCRIPTIONS,
        CATEGORY_LABELS,
        CATEGORY_ORDER,
        PROVENANCE_LABELS,
        README_END,
        README_PATH,
        README_START,
        load_document,
    )
    from .validate_catalog import validate_document
except ImportError:  # Running as `python scripts/render_catalog.py`.
    from catalog_common import (  # type: ignore[no-redef]
        CATALOG_PATH,
        CATEGORY_DESCRIPTIONS,
        CATEGORY_LABELS,
        CATEGORY_ORDER,
        PROVENANCE_LABELS,
        README_END,
        README_PATH,
        README_START,
        load_document,
    )
    from validate_catalog import validate_document  # type: ignore[no-redef]


def _cell(value: object) -> str:
    """Keep values inside a Markdown table cell."""
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_catalog(servers: list[dict]) -> str:
    """Return the generated Markdown between the README catalog markers."""
    latest_check = max(server["checked_at"] for server in servers)
    provenance_counts = "，".join(
        f"{PROVENANCE_LABELS[provenance]} {sum(server['provenance'] == provenance for server in servers)} 条"
        for provenance in PROVENANCE_LABELS
    )
    lines = [
        f"本快照最近核对日期：**{latest_check}**。共 {len(servers)} 条（{provenance_counts}）；"
        "每条固定到一个上游提交。",
        "",
        "> `reviewed` 表示已核对上游 README、许可证、限制与固定提交，**不表示本机运行验证或安全审计**；"
        "`listed` 表示仅完成初步登记；`tested` 表示维护者实际执行并留有记录。"
        "详见[收录规则](docs/INCLUSION_POLICY.md)。",
        "",
        "> **来源**：`★ 已收藏` 表示收录时该上游位于维护者 Anthonyrr98 的 GitHub Star 列表；"
        "`本机发现` 表示在维护者本机审计中发现的项目（可能已配置或仅本地克隆，不代表当前一定在运行）；"
        "`补充推荐` 表示按目录标准在线额外筛选，不代表维护者已 Star、使用或背书。"
        "审计方法见[收藏来源审计](docs/STAR_AUDIT.md)。",
        "",
    ]
    for category in CATEGORY_ORDER:
        group = [server for server in servers if server["category"] == category]
        if not group:
            continue
        lines.extend(
            [
                f"### {CATEGORY_LABELS[category]}",
                "",
                CATEGORY_DESCRIPTIONS[category],
                "",
                "| 项目 | 快速入口 | 前置条件与注意 | 许可证 | 核验 / 来源 |",
                "|---|---|---|---|---|",
            ]
        )
        for server in group:
            upstream = server["upstream"]
            commit_url = f"{upstream}/commit/{server['upstream_commit']}"
            project = (
                f"**[{_cell(server['name'])}]({upstream})**<br>"
                f"{_cell(server['summary'])}<br>"
                f"<sub>{_cell(server['language'])} · "
                f"{_cell(' / '.join(server['transports']))} · "
                f"[commit `{server['upstream_commit'][:7]}`]({commit_url}) · "
                f"[镜像]({server['mirror']}) · [源码快照]({server['snapshot']})</sub>"
            )
            quickstart = f"`{_cell(server['quickstart'])}`"
            notes = _cell(server["requirements"]) + "<br>" + _cell(server["cautions"])
            license_cell = _cell(" / ".join(server["licenses"]))
            if server.get("license_notes"):
                license_cell += f"<br><sub>{_cell(server['license_notes'])}</sub>"
            status = (
                f"`{server['status']}`<br>{PROVENANCE_LABELS[server['provenance']]}"
            )
            lines.append(
                f"| {project} | {quickstart} | {notes} | {license_cell} | {status} |"
            )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def replace_catalog(readme: str, generated: str) -> str:
    """Replace only the marked generated region of README.md."""
    if readme.count(README_START) != 1 or readme.count(README_END) != 1:
        raise ValueError("README must contain exactly one pair of catalog markers")
    start = readme.index(README_START) + len(README_START)
    end = readme.index(README_END)
    if end <= start:
        raise ValueError("catalog markers are in the wrong order")
    return readme[:start] + "\n\n" + generated.rstrip() + "\n\n" + readme[end:]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=CATALOG_PATH)
    parser.add_argument("--readme", type=Path, default=README_PATH)
    parser.add_argument(
        "--check", action="store_true", help="fail if README.md differs from generated output"
    )
    args = parser.parse_args(argv)

    try:
        document = load_document(args.catalog)
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot read catalog: {exc}", file=sys.stderr)
        return 2
    errors = validate_document(document)
    if errors:
        print("Catalog must be valid before rendering:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    generated = render_catalog(document["servers"])
    try:
        current = args.readme.read_text(encoding="utf-8")
        rendered = replace_catalog(current, generated)
    except (OSError, ValueError) as exc:
        print(f"ERROR: cannot render README: {exc}", file=sys.stderr)
        return 2

    if args.check:
        if current != rendered:
            print(
                "README catalog is out of date. Run: python scripts/render_catalog.py",
                file=sys.stderr,
            )
            return 1
        print("OK: README catalog is up to date.")
        return 0

    if current == rendered:
        print("README catalog is already up to date.")
        return 0
    args.readme.write_text(rendered, encoding="utf-8", newline="\n")
    print(f"Updated {args.readme} with {len(document['servers'])} entries.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
