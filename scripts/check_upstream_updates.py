#!/usr/bin/env python3
"""Check whether pinned upstreams have new commits and maintain one review issue."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

try:
    from .catalog_common import CATALOG_PATH, load_document, upstream_repo
except ImportError:  # Running as `python scripts/check_upstream_updates.py`.
    from catalog_common import (  # type: ignore[no-redef]
        CATALOG_PATH,
        load_document,
        upstream_repo,
    )

GITHUB_API = "https://api.github.com"
ISSUE_TITLE = "Research MCP 上游更新待审核"
ISSUE_LABEL = "upstream-updates"
ISSUE_MARKER = "<!-- research-mcp-hub:upstream-update-monitor -->"
LICENSE_FILE = re.compile(r"(^|/)(LICEN[CS]E|COPYING|NOTICE)(\.[^/]+)?$", re.IGNORECASE)


class GitHubRequestError(RuntimeError):
    def __init__(self, status: int | None, message: str, path: str):
        self.status = status
        self.path = path
        self.detail = message
        super().__init__(f"GitHub API {path}: {message}")


def github_request(
    method: str, path: str, token: str | None, body: object | None = None
) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "research-mcp-hub-upstream-monitor",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None if body is None else json.dumps(body).encode("utf-8")
    if body is not None:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(
        GITHUB_API + path, data=data, method=method, headers=headers
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        detail = str(exc)
        try:
            detail = json.loads(exc.read().decode("utf-8")).get("message", detail)
        except Exception:
            pass
        raise GitHubRequestError(exc.code, detail, path) from exc
    except urllib.error.URLError as exc:
        raise GitHubRequestError(None, str(exc.reason), path) from exc


def inline_code(value: object, limit: int = 180) -> str:
    """Render untrusted text safely inside a Markdown code span."""
    text = " ".join(str(value).split())
    if len(text) > limit:
        text = text[: limit - 1] + "…"
    text = text.replace("`", "'").replace("@", "@\u200b")
    return f"`{text}`"


def license_related(files: list[dict] | None) -> list[str]:
    if not files:
        return []
    return [
        str(item.get("filename", ""))
        for item in files
        if LICENSE_FILE.search(str(item.get("filename", "")))
    ]


def _base_result(server: dict) -> dict:
    return {
        "id": server["id"],
        "name": server["name"],
        "upstream": server["upstream"],
        "upstream_ref": server.get("upstream_ref") or "main",
        "pinned_commit": server["upstream_commit"],
    }


def check_one(server: dict, token: str | None) -> dict:
    """Inspect one catalog entry; return a JSON-serialisable result."""
    owner, repo = upstream_repo(server["upstream"])
    result = _base_result(server)
    try:
        metadata = github_request("GET", f"/repos/{owner}/{repo}", token)
        if not isinstance(metadata, dict):
            raise GitHubRequestError(None, "unexpected repository response", f"/repos/{owner}/{repo}")
        branch = result["upstream_ref"]
        encoded_branch = urllib.parse.quote(branch, safe="")
        branch_data = github_request(
            "GET", f"/repos/{owner}/{repo}/branches/{encoded_branch}", token
        )
        if not isinstance(branch_data, dict):
            raise GitHubRequestError(None, "unexpected branch response", branch)
        commit_data = branch_data["commit"]
        head_sha = str(commit_data["sha"])
        result["head_sha"] = head_sha
        result["archived"] = bool(metadata.get("archived"))
        result["head_commit"] = {
            "sha": head_sha,
            "subject": str(commit_data.get("commit", {}).get("message", "")).split("\n", 1)[0],
            "author": str(
                commit_data.get("commit", {}).get("author", {}).get("name", "")
            ),
            "date": str(
                commit_data.get("commit", {}).get("committer", {}).get("date", "")
            ),
        }
        if head_sha == result["pinned_commit"]:
            result["state"] = "up_to_date"
            return result
        result["state"] = "outdated"
        result["compare_url"] = (
            f"{server['upstream']}/compare/{result['pinned_commit']}...{head_sha}"
        )
        try:
            compared = github_request(
                "GET",
                f"/repos/{owner}/{repo}/compare/{result['pinned_commit']}...{head_sha}",
                token,
            )
            if not isinstance(compared, dict):
                raise GitHubRequestError(None, "unexpected compare response", "compare")
            result["compare_status"] = compared.get("status")
            result["ahead_by"] = compared.get("ahead_by")
            result["behind_by"] = compared.get("behind_by")
            result["commits"] = [
                {
                    "sha": str(item.get("sha", "")),
                    "subject": str(item.get("commit", {}).get("message", "")).split(
                        "\n", 1
                    )[0],
                    "author": str(item.get("commit", {}).get("author", {}).get("name", "")),
                    "date": str(item.get("commit", {}).get("committer", {}).get("date", "")),
                }
                for item in compared.get("commits", [])
            ]
            files = compared.get("files") or []
            result["files_count"] = len(files)
            result["files_truncated"] = len(files) >= 300
            result["license_files"] = license_related(files)
        except GitHubRequestError as exc:
            result["compare_error"] = str(exc)
        try:
            release = github_request("GET", f"/repos/{owner}/{repo}/releases/latest", token)
            if isinstance(release, dict):
                result["latest_release"] = {
                    "tag_name": str(release.get("tag_name", "")),
                    "name": str(release.get("name", "")),
                    "published_at": str(release.get("published_at", "")),
                    "html_url": str(release.get("html_url", "")),
                }
        except GitHubRequestError as exc:
            if exc.status != 404:
                result["release_error"] = str(exc)
        return result
    except (GitHubRequestError, KeyError, TypeError) as exc:
        result["state"] = "error"
        result["error"] = str(exc)
        return result


def check_all(servers: list[dict], token: str | None) -> list[dict]:
    return [check_one(server, token) for server in servers]


def _commit_lines(result: dict) -> list[str]:
    commits = result.get("commits") or []
    if not commits:
        return []
    recent = list(reversed(commits[-10:]))
    lines = [
        "",
        "<details>",
        f"<summary>最近提交（展示 {len(recent)} / {len(commits)} 条）</summary>",
        "",
    ]
    for commit in recent:
        lines.append(
            f"- {inline_code(str(commit.get('sha', ''))[:7])} — "
            f"{inline_code(commit.get('subject', ''), 160)} "
            f"({inline_code(commit.get('author', ''), 60)}, {inline_code(commit.get('date', ''), 32)})"
        )
    lines += ["", "</details>"]
    return lines


def render_report(results: list[dict], checked_at: datetime, repository: str) -> str:
    """Build the single tracking issue / step summary Markdown."""
    outdated = [item for item in results if item["state"] == "outdated"]
    errors = [item for item in results if item["state"] == "error"]
    current = [item for item in results if item["state"] == "up_to_date"]
    lines = [
        ISSUE_MARKER,
        "# Research MCP 上游更新检查",
        "",
        f"- 检查时间：**{checked_at.astimezone(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}**",
        f"- 目录：[{repository}](https://github.com/{repository})",
        f"- 结果：**{len(outdated)} 个上游有新提交**，{len(errors)} 个检查失败，{len(current)} 个未变化。",
        "",
        "> 本报告只提示上游新提交，不会自动修改固定提交、同步 fork 或快照，也不会执行上游代码。",
        "",
    ]
    for item in outdated:
        pinned = item["pinned_commit"]
        head = item["head_sha"]
        lines += [
            f"## 有新提交：[{item['name']}]({item['upstream']})",
            "",
            f"- 固定提交：[`{pinned[:7]}`]({item['upstream']}/commit/{pinned})",
            f"- 上游最新：`{head[:7]}`，分支 `{item['upstream_ref']}`"
            + (f"；[查看比较]({item['compare_url']})" if item.get("compare_url") else ""),
        ]
        if item.get("archived"):
            lines.append("- 注意：上游仓库当前标记为 **archived**。")
        if "compare_error" in item:
            lines.append(f"- 比较失败：{inline_code(item['compare_error'], 240)}")
        else:
            text = (
                f"- 比较状态：`{item.get('compare_status', 'unknown')}`，"
                f"新提交数：**{item.get('ahead_by', '未知')}**"
            )
            if item.get("behind_by"):
                text += f"，落后上游：{item['behind_by']}"
            lines.append(text)
            license_files = item.get("license_files") or []
            if license_files:
                lines.append(
                    "- **许可证相关文件出现变动：** "
                    + "、".join(inline_code(name, 140) for name in license_files)
                    + "。更新前请人工核对上游许可证和 NOTICE。"
                )
            elif item.get("files_truncated"):
                lines.append(
                    "- 比较文件清单在 300 条处截断，未据此确认许可证文件是否变化；请人工核对。"
                )
            else:
                lines.append("- 未在比较返回的文件清单中发现 LICENSE / COPYING / NOTICE 变更。")
        release = item.get("latest_release")
        if release:
            lines.append(
                f"- 最新 GitHub Release：`{release['tag_name']}`"
                + (f"（{release['published_at'][:10]}）" if release.get("published_at") else "")
                + (f"，[查看]({release['html_url']})" if release.get("html_url") else "")
            )
        if item.get("release_error"):
            lines.append(f"- Release 查询失败：{inline_code(item['release_error'], 200)}")
        head_commit = item.get("head_commit")
        if head_commit:
            lines.append(
                f"- 最新提交：{inline_code(head_commit['sha'][:7])} — "
                f"{inline_code(head_commit['subject'], 160)} "
                f"({inline_code(head_commit['author'], 60)}, {inline_code(head_commit['date'], 32)})"
            )
        lines += _commit_lines(item)
        lines.append("")
    if errors:
        lines += ["## 检查失败", ""]
        for item in errors:
            lines.append(
                f"- [{item['name']}]({item['upstream']})：{inline_code(item.get('error', 'unknown error'), 300)}"
            )
        lines.append("")
    if current:
        lines += ["## 未变化", ""]
        for item in current:
            lines.append(
                f"- [{item['name']}]({item['upstream']}) — 固定提交 `{item['pinned_commit'][:7]}`"
            )
        lines.append("")
    if outdated or errors:
        lines += [
            "## 审核后更新（由维护者手动执行）",
            "",
            "- [ ] 阅读提交、Release、依赖和许可证变化，在隔离环境运行相关测试",
            "- [ ] 更新 `catalog/servers.toml` 的 `upstream_commit`、`upstream_commit_at`、`checked_at` 并重新生成 README",
            "- [ ] 同步对应的 `mirror` fork，确认固定提交存在于 fork 中",
            "- [ ] 为新的固定提交创建新的 `snapshot-YYYY-MM-DD` Release，不覆盖旧快照",
        ]
    elif not results:
        lines.append("目录中没有可检查的条目。")
    else:
        lines.append("截至检查时，目录固定的版本仍是各自跟踪上游分支的最新提交。")
    return "\n".join(lines).rstrip() + "\n"


def ensure_label(repository: str, token: str) -> None:
    try:
        github_request(
            "POST",
            f"/repos/{repository}/labels",
            token,
            {
                "name": ISSUE_LABEL,
                "color": "0e8a16",
                "description": "Weekly upstream update monitor for research-mcp-hub",
            },
        )
    except GitHubRequestError as exc:
        if exc.status != 422:  # 422 means the label already exists.
            raise


def find_tracking_issue(repository: str, token: str, only_open: bool = False) -> dict | None:
    state = "open" if only_open else "all"
    result = github_request(
        "GET",
        f"/repos/{repository}/issues?state={state}&labels={ISSUE_LABEL}&per_page=100&sort=updated&direction=desc",
        token,
    )
    if not isinstance(result, list):
        return None
    for issue in result:
        if "pull_request" in issue:
            continue
        if ISSUE_MARKER in (issue.get("body") or ""):
            return issue
    return None


def publish_issue(repository: str, token: str, report: str, has_attention: bool, checked_at: datetime) -> str:
    """Create/update the single issue, or close it when everything is current."""
    existing = find_tracking_issue(repository, token)
    if has_attention:
        ensure_label(repository, token)
        if existing:
            payload = {"title": ISSUE_TITLE, "body": report, "state": "open"}
            github_request("PATCH", f"/repos/{repository}/issues/{existing['number']}", token, payload)
            return f"updated or reopened issue #{existing['number']} {existing['html_url']}"
        created = github_request(
            "POST",
            f"/repos/{repository}/issues",
            token,
            {"title": ISSUE_TITLE, "body": report, "labels": [ISSUE_LABEL]},
        )
        if isinstance(created, dict):
            return f"created issue #{created.get('number')} {created.get('html_url', '')}"
        return "created issue"
    if existing and existing.get("state") == "open":
        github_request(
            "POST",
            f"/repos/{repository}/issues/{existing['number']}/comments",
            token,
            {
                "body": "截至 {} UTC，所有固定提交仍是各自跟踪上游分支的最新提交，没有待审核的新提交。自动关闭此跟踪 Issue。".format(
                    checked_at.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M")
                )
            },
        )
        github_request(
            "PATCH",
            f"/repos/{repository}/issues/{existing['number']}",
            token,
            {"state": "closed"},
        )
        return f"closed issue #{existing['number']}"
    return "no issue action (no pending updates)"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=CATALOG_PATH)
    parser.add_argument(
        "--repository",
        default=os.environ.get("GITHUB_REPOSITORY", "anthonyrr98-research/research-mcp-hub"),
        help="owner/repo that owns the tracking Issue (default: GITHUB_REPOSITORY)",
    )
    parser.add_argument(
        "--report",
        type=Path,
        help="optional path to write the Markdown report",
    )
    parser.add_argument(
        "--summary",
        type=Path,
        default=Path(os.environ["GITHUB_STEP_SUMMARY"])
        if os.environ.get("GITHUB_STEP_SUMMARY")
        else None,
        help="append the report to this Markdown file (default: GITHUB_STEP_SUMMARY in Actions)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="check and print the report, but do not create or update the tracking Issue",
    )
    args = parser.parse_args(argv)
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

    try:
        servers = load_document(args.catalog)["servers"]
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: cannot read catalog: {exc}", file=sys.stderr)
        return 2

    checked_at = datetime.now(timezone.utc)
    results = check_all(servers, token)
    report = render_report(results, checked_at, args.repository)
    if args.report:
        args.report.write_text(report, encoding="utf-8", newline="\n")
    if args.summary:
        with args.summary.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(report + "\n")
    outdated = sum(item["state"] == "outdated" for item in results)
    errors = sum(item["state"] == "error" for item in results)
    print(f"checked={len(results)} outdated={outdated} errors={errors} dry_run={args.dry_run}")
    if args.dry_run:
        print(report)
        return 1 if errors else 0
    if not token:
        print("ERROR: GITHUB_TOKEN or GH_TOKEN is required to maintain the tracking Issue", file=sys.stderr)
        return 2
    try:
        print(publish_issue(args.repository, token, report, outdated + errors > 0, checked_at))
    except GitHubRequestError as exc:
        print(f"ERROR: cannot update tracking issue: {exc}", file=sys.stderr)
        return 1
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
