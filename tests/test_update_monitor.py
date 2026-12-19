"""Tests for the weekly upstream update monitor renderer."""

from __future__ import annotations

import unittest
from datetime import datetime, timezone

from scripts.check_upstream_updates import ISSUE_MARKER, license_related, render_report


class UpdateMonitorTests(unittest.TestCase):
    def test_license_file_detection(self) -> None:
        files = [
            {"filename": "LICENSE"},
            {"filename": "docs/NOTICE.txt"},
            {"filename": "src/app.py"},
            {"filename": "vendor/MIT-LICENSE"},
        ]
        self.assertEqual(license_related(files), ["LICENSE", "docs/NOTICE.txt"])

    def test_report_lists_outdated_repo_and_sanitizes_untrusted_text(self) -> None:
        results = [
            {
                "id": "demo",
                "name": "Demo MCP",
                "upstream": "https://github.com/example/demo-mcp",
                "upstream_ref": "main",
                "pinned_commit": "a" * 40,
                "head_sha": "b" * 40,
                "state": "outdated",
                "compare_url": "https://github.com/example/demo-mcp/compare/" + "a" * 40 + "..." + "b" * 40,
                "compare_status": "ahead",
                "ahead_by": 2,
                "behind_by": 0,
                "commits": [
                    {"sha": "b" * 40, "subject": "Fix @mention <script>", "author": "alice", "date": "2026-12-19T00:00:00Z"},
                    {"sha": "c" * 40, "subject": "Update LICENSE", "author": "bob", "date": "2026-12-18T00:00:00Z"},
                ],
                "license_files": ["LICENSE"],
                "head_commit": {"sha": "b" * 40, "subject": "Fix @mention <script>", "author": "alice", "date": "2026-12-19T00:00:00Z"},
                "latest_release": {"tag_name": "v1.2.3", "published_at": "2026-12-19T00:00:00Z", "html_url": "https://github.com/example/demo-mcp/releases/tag/v1.2.3"},
            },
            {
                "id": "current",
                "name": "Current MCP",
                "upstream": "https://github.com/example/current-mcp",
                "upstream_ref": "main",
                "pinned_commit": "d" * 40,
                "state": "up_to_date",
            },
        ]
        report = render_report(results, datetime(2026, 12, 20, 4, 0, tzinfo=timezone.utc), "anthonyrr98-research/research-mcp-hub")
        self.assertIn(ISSUE_MARKER, report)
        self.assertIn("1 个上游有新提交", report)
        self.assertIn("Demo MCP", report)
        self.assertIn("LICENSE", report)
        self.assertIn("ahead", report)
        self.assertIn("Fix @\u200bmention <script>", report)
        self.assertNotIn("`Fix @mention", report)
        self.assertIn("Current MCP", report)
        self.assertIn("审核后更新", report)

    def test_report_without_updates(self) -> None:
        report = render_report(
            [
                {
                    "id": "current",
                    "name": "Current MCP",
                    "upstream": "https://github.com/example/current-mcp",
                    "upstream_ref": "main",
                    "pinned_commit": "d" * 40,
                    "state": "up_to_date",
                }
            ],
            datetime(2026, 12, 20, tzinfo=timezone.utc),
            "anthonyrr98-research/research-mcp-hub",
        )
        self.assertIn("0 个上游有新提交", report)
        self.assertIn("仍是各自跟踪上游分支的最新提交", report)
        self.assertNotIn("审核后更新", report)

    def test_report_includes_errors(self) -> None:
        report = render_report(
            [
                {
                    "id": "broken",
                    "name": "Broken MCP",
                    "upstream": "https://github.com/example/broken-mcp",
                    "upstream_ref": "main",
                    "pinned_commit": "e" * 40,
                    "state": "error",
                    "error": "HTTP 403 rate limited",
                }
            ],
            datetime(2026, 12, 20, tzinfo=timezone.utc),
            "anthonyrr98-research/research-mcp-hub",
        )
        self.assertIn("检查失败", report)
        self.assertIn("Broken MCP", report)
        self.assertIn("HTTP 403 rate limited", report)


if __name__ == "__main__":
    unittest.main()
