"""Shared constants and loaders for the research-mcp-hub scripts."""

from __future__ import annotations

import tomllib
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "catalog" / "servers.toml"
README_PATH = ROOT / "README.md"
README_START = "<!-- CATALOG:START -->"
README_END = "<!-- CATALOG:END -->"

CATEGORY_ORDER = (
    "literature",
    "materials-and-chemistry",
    "life-sciences",
    "data-and-computing",
)

CATEGORY_LABELS = {
    "literature": "文献、引文与学术检索",
    "materials-and-chemistry": "材料、化学与晶体学",
    "life-sciences": "生命科学",
    "data-and-computing": "数据分析与计算环境",
}

CATEGORY_DESCRIPTIONS = {
    "literature": "检索论文、管理文献库、阅读原文与引文。",
    "materials-and-chemistry": "晶体与材料性质、化学结构、生物活性与实验室仪器。",
    "life-sciences": "蛋白结构、基因组与生物信息学数据库。",
    "data-and-computing": "在计算环境中读写、运行和分析研究数据。",
}

STATUSES = ("listed", "reviewed", "tested")
PROVENANCES = ("starred", "local", "editor-picked")
PROVENANCE_LABELS = {
    "starred": "★ 已收藏",
    "local": "本机发现",
    "editor-picked": "补充推荐",
}
TRANSPORTS = ("stdio", "streamable-http", "sse")


def load_document(path: Path = CATALOG_PATH) -> dict:
    """Load the TOML catalog using only the Python standard library."""
    with path.open("rb") as handle:
        return tomllib.load(handle)


def upstream_repo(url: str) -> tuple[str, str]:
    """Return (owner, repo) for a canonical GitHub repository URL."""
    parts = urlsplit(url)
    path_parts = [part for part in parts.path.split("/") if part]
    if (
        parts.scheme != "https"
        or parts.netloc.lower() != "github.com"
        or len(path_parts) != 2
        or parts.query
        or parts.fragment
    ):
        raise ValueError("upstream must be https://github.com/<owner>/<repo>")
    return path_parts[0], path_parts[1]
