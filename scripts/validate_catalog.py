#!/usr/bin/env python3
"""Validate the catalog offline, and optionally confirm upstreams on GitHub."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

try:
    from .catalog_common import (
        CATALOG_PATH,
        CATEGORY_ORDER,
        PROVENANCES,
        STATUSES,
        TRANSPORTS,
        load_document,
        upstream_repo,
    )
except ImportError:  # Running as `python scripts/validate_catalog.py`.
    from catalog_common import (  # type: ignore[no-redef]
        CATALOG_PATH,
        CATEGORY_ORDER,
        PROVENANCES,
        STATUSES,
        TRANSPORTS,
        load_document,
        upstream_repo,
    )

GITHUB_API = "https://api.github.com"
REQUIRED_FIELDS = (
    "id",
    "name",
    "upstream",
    "upstream_ref",
    "mirror",
    "snapshot",
    "category",
    "summary",
    "language",
    "licenses",
    "transports",
    "status",
    "provenance",
    "upstream_commit",
    "upstream_commit_at",
    "checked_at",
    "quickstart",
    "requirements",
    "cautions",
    "tags",
)
OPTIONAL_FIELDS = (
    "license_notes",
    "starred_at",
    "tested_at",
    "tested_environment",
    "test_notes",
)
HEX_SHA = re.compile(r"^[0-9a-f]{40}$")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
TAG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
LICENSE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+-]*$")


def _is_nonempty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _iso_timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a UTC offset")
    return parsed.astimezone(timezone.utc)


def validate_document(document: dict) -> list[str]:
    """Return human-readable validation errors; an empty list means valid."""
    errors: list[str] = []
    if document.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    servers = document.get("servers")
    if not isinstance(servers, list) or not servers:
        return errors + ["catalog must contain at least one [[servers]] entry"]

    seen_ids: set[str] = set()
    seen_upstreams: set[str] = set()
    for index, server in enumerate(servers):
        if not isinstance(server, dict):
            errors.append(f"servers[{index}] must be a table")
            continue
        label = f"servers[{index}] ({server.get('id', 'missing id')})"
        allowed = set(REQUIRED_FIELDS) | set(OPTIONAL_FIELDS)
        errors.extend(
            f"{label}: unknown field {key!r}" for key in sorted(set(server) - allowed)
        )
        for field in REQUIRED_FIELDS:
            if field not in server:
                errors.append(f"{label}: missing required field {field!r}")

        for field in (
            "id",
            "name",
            "upstream",
            "upstream_ref",
            "mirror",
            "snapshot",
            "category",
            "summary",
            "language",
            "status",
            "quickstart",
            "requirements",
            "cautions",
        ):
            if field in server and not _is_nonempty_string(server[field]):
                errors.append(f"{label}: {field} must be a non-empty string")
        for field in OPTIONAL_FIELDS:
            if field in server and not _is_nonempty_string(server[field]):
                errors.append(f"{label}: {field} must be a non-empty string when present")

        server_id = server.get("id")
        if isinstance(server_id, str):
            if not ID_RE.fullmatch(server_id):
                errors.append(f"{label}: id must be a lowercase slug using letters, digits and hyphens")
            if server_id in seen_ids:
                errors.append(f"{label}: duplicate id {server_id!r}")
            seen_ids.add(server_id)

        upstream = server.get("upstream")
        try:
            owner, repo = upstream_repo(upstream) if isinstance(upstream, str) else ("", "")
            if not re.fullmatch(r"[A-Za-z0-9_.-]+", owner) or not re.fullmatch(
                r"[A-Za-z0-9_.-]+", repo
            ):
                raise ValueError("owner/repo contains unsupported characters")
            if isinstance(upstream, str) and upstream in seen_upstreams:
                errors.append(f"{label}: duplicate upstream {upstream!r}")
            if isinstance(upstream, str):
                seen_upstreams.add(upstream)
        except ValueError as exc:
            errors.append(f"{label}: upstream: {exc}")

        upstream_ref = server.get("upstream_ref")
        if isinstance(upstream_ref, str) and not re.fullmatch(
            r"[A-Za-z0-9._/-]+", upstream_ref
        ):
            errors.append(f"{label}: upstream_ref must be a branch name without whitespace")

        if isinstance(upstream, str):
            mirror = server.get("mirror")
            if isinstance(mirror, str):
                try:
                    mirror_owner, mirror_repo = upstream_repo(mirror)
                    if mirror_owner != "anthonyrr98-research":
                        errors.append(
                            f"{label}: mirror must be under the anthonyrr98-research GitHub organization"
                        )
                    if isinstance(server_id, str) and mirror_repo != server_id:
                        errors.append(f"{label}: mirror repository name must equal id")
                except ValueError as exc:
                    errors.append(f"{label}: mirror: {exc}")

            snapshot = server.get("snapshot")
            snapshot_prefix = (
                "https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/"
            )
            if isinstance(snapshot, str) and not snapshot.startswith(snapshot_prefix):
                errors.append(
                    f"{label}: snapshot must point into the research-mcp-archive release assets"
                )

        if server.get("category") not in CATEGORY_ORDER:
            errors.append(f"{label}: category must be one of {', '.join(CATEGORY_ORDER)}")
        if server.get("status") not in STATUSES:
            errors.append(f"{label}: status must be one of {', '.join(STATUSES)}")
        if server.get("provenance") not in PROVENANCES:
            errors.append(f"{label}: provenance must be one of {', '.join(PROVENANCES)}")

        licenses = server.get("licenses")
        if not isinstance(licenses, list) or not licenses or not all(
            isinstance(item, str) and LICENSE_RE.fullmatch(item) for item in licenses
        ):
            errors.append(f"{label}: licenses must be a non-empty list of SPDX-like identifiers")

        transports = server.get("transports")
        if not isinstance(transports, list) or not transports or not all(
            item in TRANSPORTS for item in transports
        ):
            errors.append(f"{label}: transports must be a non-empty subset of {', '.join(TRANSPORTS)}")

        tags = server.get("tags")
        if not isinstance(tags, list) or not tags or not all(
            isinstance(item, str) and TAG_RE.fullmatch(item) for item in tags
        ):
            errors.append(f"{label}: tags must be a non-empty list of lowercase hyphenated tags")

        commit = server.get("upstream_commit")
        if not isinstance(commit, str) or not HEX_SHA.fullmatch(commit):
            errors.append(f"{label}: upstream_commit must be a 40-character lowercase git SHA")

        checked_at = server.get("checked_at")
        try:
            checked_date = date.fromisoformat(checked_at) if isinstance(checked_at, str) else None
            if checked_date is None:
                raise ValueError("missing")
        except ValueError:
            errors.append(f"{label}: checked_at must be an ISO date (YYYY-MM-DD)")
            checked_date = None
        try:
            commit_at = _iso_timestamp(server["upstream_commit_at"])
            if checked_date is not None and commit_at.date() > checked_date:
                errors.append(f"{label}: upstream_commit_at is later than checked_at")
        except (KeyError, TypeError, ValueError):
            errors.append(f"{label}: upstream_commit_at must be an ISO timestamp with timezone")

        if server.get("provenance") == "starred":
            try:
                starred_at = _iso_timestamp(server["starred_at"])
                if checked_date is not None and starred_at.date() > checked_date:
                    errors.append(f"{label}: starred_at is later than checked_at")
            except (KeyError, TypeError, ValueError):
                errors.append(
                    f"{label}: provenance 'starred' requires starred_at as an ISO timestamp with timezone"
                )
        elif server.get("provenance") != "starred" and "starred_at" in server:
            errors.append(f"{label}: starred_at is only allowed when provenance is 'starred'")

        if server.get("status") == "tested":
            for field in ("tested_at", "tested_environment", "test_notes"):
                if field not in server:
                    errors.append(f"{label}: status 'tested' requires {field!r}")

    return errors


def _github_get(path: str, token: str | None) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "research-mcp-hub-catalog-validator",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(GITHUB_API + path, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            detail = json.loads(exc.read().decode("utf-8")).get("message", "")
        except Exception:
            pass
        raise RuntimeError(f"GitHub API GET {path}: HTTP {exc.code} {detail}".strip()) from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"GitHub API GET {path}: {exc.reason}") from exc


def validate_remote(servers: list[dict], token: str | None = None) -> list[str]:
    """Confirm upstreams, own mirror forks and pinned commits exist."""
    errors: list[str] = []
    for server in servers:
        owner, repo = upstream_repo(server["upstream"])
        full_name = f"{owner}/{repo}"
        try:
            metadata = _github_get(f"/repos/{owner}/{repo}", token)
            if metadata.get("full_name", "").lower() != full_name.lower():
                errors.append(f"{full_name}: GitHub returned an unexpected repository")
            if metadata.get("archived"):
                errors.append(f"{full_name}: upstream is archived; review or remove the entry")
            if metadata.get("fork"):
                errors.append(f"{full_name}: upstream looks like a fork; link the canonical repository")
            commit = _github_get(
                f"/repos/{owner}/{repo}/commits/{server['upstream_commit']}", token
            )
            if commit.get("sha") != server["upstream_commit"]:
                errors.append(f"{full_name}: pinned commit lookup returned a different SHA")
            else:
                print(f"  ok {full_name} @ {server['upstream_commit'][:7]}")
        except (RuntimeError, ValueError) as exc:
            errors.append(f"{full_name}: {exc}")

        try:
            mirror_owner, mirror_repo = upstream_repo(server["mirror"])
            mirror_full_name = f"{mirror_owner}/{mirror_repo}"
            mirror_metadata = _github_get(
                f"/repos/{mirror_owner}/{mirror_repo}", token
            )
            if mirror_metadata.get("full_name", "").lower() != mirror_full_name.lower():
                errors.append(f"{mirror_full_name}: GitHub returned an unexpected mirror repository")
            if not mirror_metadata.get("fork"):
                errors.append(f"{mirror_full_name}: mirror is not a GitHub fork")
            parent = mirror_metadata.get("parent") or {}
            parent_name = parent.get("full_name", "")
            if parent_name.lower() != full_name.lower():
                errors.append(
                    f"{mirror_full_name}: mirror parent is {parent_name or 'missing'}, "
                    f"expected {full_name}"
                )
            mirror_commit = _github_get(
                f"/repos/{mirror_owner}/{mirror_repo}/commits/{server['upstream_commit']}",
                token,
            )
            if mirror_commit.get("sha") != server["upstream_commit"]:
                errors.append(f"{mirror_full_name}: mirror does not expose the pinned commit")
            else:
                print(
                    f"  ok mirror {mirror_full_name} @ {server['upstream_commit'][:7]}"
                )
        except (RuntimeError, ValueError) as exc:
            errors.append(f"{full_name} mirror: {exc}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=CATALOG_PATH)
    parser.add_argument(
        "--check-remote",
        action="store_true",
        help="also check upstream repositories and pinned commits on GitHub (network required)",
    )
    args = parser.parse_args(argv)
    try:
        document = load_document(args.catalog)
    except (OSError, ValueError) as exc:  # tomllib.TOMLDecodeError is a ValueError.
        print(f"ERROR: cannot read catalog: {exc}", file=sys.stderr)
        return 2

    errors = validate_document(document)
    if errors:
        print(f"Catalog validation failed with {len(errors)} error(s):", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    servers = document["servers"]
    print(f"OK: {len(servers)} catalog entries are valid.")

    if args.check_remote:
        print("Checking upstream repositories, mirror forks and pinned commits on GitHub...")
        remote_errors = validate_remote(
            servers, token=os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        )
        if remote_errors:
            print(f"Remote validation failed with {len(remote_errors)} error(s):", file=sys.stderr)
            for error in remote_errors:
                print(f"  - {error}", file=sys.stderr)
            return 1
        print("OK: all upstream repositories, mirror forks and pinned commits are reachable.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
