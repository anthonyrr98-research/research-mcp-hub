"""Regression tests for catalog validation and README rendering."""

from __future__ import annotations

import copy
import unittest

from scripts.catalog_common import CATALOG_PATH, README_PATH, load_document
from scripts.render_catalog import render_catalog, replace_catalog
from scripts.validate_catalog import validate_document


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.document = load_document(CATALOG_PATH)
        cls.servers = cls.document["servers"]

    def test_catalog_is_valid(self) -> None:
        self.assertEqual(validate_document(self.document), [])

    def test_ids_and_upstreams_are_unique(self) -> None:
        ids = [server["id"] for server in self.servers]
        upstreams = [server["upstream"] for server in self.servers]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(upstreams), len(set(upstreams)))

    def test_readme_catalog_is_rendered(self) -> None:
        current = README_PATH.read_text(encoding="utf-8")
        expected = replace_catalog(current, render_catalog(self.servers))
        self.assertEqual(current, expected)

    def test_duplicate_entry_is_rejected(self) -> None:
        broken = copy.deepcopy(self.document)
        broken["servers"].append(copy.deepcopy(self.servers[0]))
        errors = validate_document(broken)
        self.assertTrue(any("duplicate id" in error for error in errors))
        self.assertTrue(any("duplicate upstream" in error for error in errors))

    def test_unknown_field_is_rejected(self) -> None:
        broken = copy.deepcopy(self.document)
        broken["servers"][0]["licence"] = "MIT"
        errors = validate_document(broken)
        self.assertTrue(any("unknown field 'licence'" in error for error in errors))

    def test_missing_mirror_is_rejected(self) -> None:
        broken = copy.deepcopy(self.document)
        del broken["servers"][0]["mirror"]
        errors = validate_document(broken)
        self.assertTrue(any("missing required field 'mirror'" in error for error in errors))

    def test_snapshot_must_point_to_archive_release(self) -> None:
        broken = copy.deepcopy(self.document)
        broken["servers"][0]["snapshot"] = "https://example.com/not-an-archive.tar.gz"
        errors = validate_document(broken)
        self.assertTrue(any("snapshot must point into" in error for error in errors))

    def test_starred_entry_requires_starred_at(self) -> None:
        broken = copy.deepcopy(self.document)
        del broken["servers"][0]["starred_at"]
        errors = validate_document(broken)
        self.assertTrue(any("requires starred_at" in error for error in errors))

    def test_non_starred_entries_reject_starred_at(self) -> None:
        for provenance in ("local", "editor-picked"):
            with self.subTest(provenance=provenance):
                broken = copy.deepcopy(self.document)
                target = next(
                    server for server in broken["servers"] if server["provenance"] == provenance
                )
                target["starred_at"] = "2026-01-01T00:00:00Z"
                errors = validate_document(broken)
                self.assertTrue(
                    any("only allowed when provenance is 'starred'" in error for error in errors)
                )


if __name__ == "__main__":
    unittest.main()
