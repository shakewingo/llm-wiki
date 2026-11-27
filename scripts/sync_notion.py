#!/usr/bin/env python3
"""Direct Notion API sync for explicitly registered wiki sources."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from wiki_tools import ROOT, build_graph, lint


API = "https://api.notion.com/v1"
API_VERSION = "2026-03-11"
REGISTRY = ROOT / "sources" / "registry.json"
REPORT = ROOT / "generated" / "reports" / "notion-sync-plan.json"

# Notion markdown embeds signed S3 URLs whose query strings change on every
# fetch. Strip them before hashing so the body hash stays stable.
URL_QUERY = re.compile(r'(https?://[^\s\)\]>"]+?)\?[^\s\)\]>"]*')


# Child pages embedded in a database row are followed this many levels deep
# (row = 0). Overridable per database record with `expand_depth` / `max_pages`.
MAX_CHILD_DEPTH = 2
MAX_PAGES_PER_DATABASE = 200


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def token() -> str:
    value = os.environ.get("NOTION_API_KEY")
    if not value:
        raise RuntimeError("NOTION_API_KEY is not set")
    return value


def headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token()}",
        "Notion-Version": API_VERSION,
        "User-Agent": "llm-wiki-sync/1",
    }


def send(request: urllib.request.Request) -> dict[str, Any]:
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            if exc.code != 429 or attempt == 3:
                raise
            retry_after = float(exc.headers.get("Retry-After", "1"))
            time.sleep(min(max(retry_after, 0.1), 30))
    raise RuntimeError("Notion request retry loop exited unexpectedly")


def api_get(path: str, query: dict[str, Any] | None = None) -> dict[str, Any]:
    url = API + path
    if query:
        url += "?" + urllib.parse.urlencode(query)
    return send(urllib.request.Request(url, headers=headers()))


def api_post(path: str, body: dict[str, Any]) -> dict[str, Any]:
    request = urllib.request.Request(
        API + path,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={**headers(), "Content-Type": "application/json"},
    )
    return send(request)


def canonical_uuid(value: str) -> str:
    """Notion accepts 32 hex chars in URLs but requires 8-4-4-4-12 in API paths."""
    raw = value.replace("-", "")
    if len(raw) != 32:
        raise RuntimeError(f"not a 32-character Notion id: {value}")
    return f"{raw[0:8]}-{raw[8:12]}-{raw[12:16]}-{raw[16:20]}-{raw[20:32]}"


def page_id_for(source_id: str) -> str:
    provider, separator, page_id = source_id.partition(":")
    if provider != "notion" or not separator or not page_id:
        raise RuntimeError(f"not a Notion source ID: {source_id}")
    return canonical_uuid(page_id)


def page_title(page: dict[str, Any]) -> str:
    for prop in page.get("properties", {}).values():
        if prop.get("type") == "title":
            return "".join(part.get("plain_text", "") for part in prop.get("title", []))
    return ""


def retrieve_page(source_id: str) -> dict[str, Any]:
    return api_get(f"/pages/{page_id_for(source_id)}")


def retrieve_markdown(page_or_block_id: str) -> dict[str, Any]:
    return api_get(f"/pages/{page_or_block_id}/markdown")


def fetch_markdown_parts(page_id: str) -> list[dict[str, Any]]:
    """Fetch a page plus any large subtrees Notion reports as unknown blocks."""
    pending = [page_id]
    seen = set()
    parts = []
    while pending:
        current = pending.pop(0)
        if current in seen:
            continue
        seen.add(current)
        part = retrieve_markdown(current)
        parts.append(part)
        pending.extend(
            block_id
            for block_id in part.get("unknown_block_ids", [])
            if block_id not in seen
        )
    return parts


def normalize_markdown(markdown: str) -> str:
    return URL_QUERY.sub(r"\1", markdown)


CHILD_PAGE = re.compile(r'<page url="[^"]*?([0-9a-f]{32})"[^>]*>(.*?)</page>', re.S)


def fetch_body(source_id: str) -> str:
    parts = fetch_markdown_parts(page_id_for(source_id))
    return "\n".join(normalize_markdown(part.get("markdown", "")) for part in parts)


def hash_body(body: str) -> str:
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def content_hash(source_id: str) -> str:
    """Hash the page body only, ignoring volatile signed URLs."""
    return hash_body(fetch_body(source_id))


def child_pages(body: str) -> list[tuple[str, str]]:
    """Child pages linked from a page body, as (source_id, title)."""
    found: list[tuple[str, str]] = []
    seen: set[str] = set()
    for raw, title in CHILD_PAGE.findall(body):
        source_id = f"notion:{canonical_uuid(raw)}"
        if source_id in seen:
            continue
        seen.add(source_id)
        found.append((source_id, re.sub(r"\s+", " ", title).strip()))
    return found


def read_registry() -> dict[str, Any]:
    return json.loads(REGISTRY.read_text())


def atomic_write_registry(registry: dict[str, Any]) -> None:
    temporary = REGISTRY.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n")
    temporary.replace(REGISTRY)


def notion_records(registry: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        item for item in registry["sources"] if item.get("provider") == "notion"
    ]


def database_records(registry: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        item for item in registry["sources"] if item.get("provider") == "notion-db"
    ]


def data_source_id_for(source_id: str) -> str:
    provider, separator, data_source = source_id.partition(":")
    if provider != "notion-db" or not separator or not data_source:
        raise RuntimeError(f"not a Notion database source ID: {source_id}")
    return data_source


def query_data_source(data_source_id: str) -> list[dict[str, Any]]:
    """Enumerate every row of a Notion data source, ignoring view filters."""
    results: list[dict[str, Any]] = []
    cursor = None
    while True:
        body: dict[str, Any] = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        payload = api_post(f"/data_sources/{data_source_id}/query", body)
        results.extend(payload.get("results") or [])
        if not payload.get("has_more"):
            break
        cursor = payload.get("next_cursor")
        if not cursor:
            break
        time.sleep(0.35)
    return results


def slugify(title: str, page_id: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return base or f"notion-{page_id.replace('-', '')[:8]}"


def record_belongs_to(record: dict[str, Any], database_source_id: str) -> bool:
    if record.get("parent_db") == database_source_id:
        return True
    if record.get("provider") != "notion":
        return False
    collection = f"collection://{data_source_id_for(database_source_id)}"
    return record.get("knowledge_base") == collection


def new_page_record(
    source_id: str,
    title: str,
    page: dict[str, Any],
    database: dict[str, Any],
    parent: tuple[str, str] | None = None,
) -> dict[str, Any]:
    page_id = source_id.partition(":")[2]
    version = page.get("last_edited_time")
    record: dict[str, Any] = {
        "source_id": source_id,
        "provider": "notion",
        "knowledge_base": database.get("knowledge_base")
        or f"collection://{data_source_id_for(database['source_id'])}",
        "knowledge_base_name": database.get("title"),
        "slug": slugify(title, page_id),
        "title": title,
        "url": page.get("url")
        or f"https://app.notion.com/p/{page_id.replace('-', '')}",
        "content_updated_at": version,
        "latest_version_id": version,
        "last_ingested_version": None,
        "last_ingested_at": None,
        "scope": "unreviewed",
        "scope_reason": "Discovered automatically; review before it can update wiki pages.",
        "concepts": [],
        "public": False,
        "status": "live",
        "api_version": API_VERSION,
        "content_hash": None,
    }
    if parent is None:
        record["parent_db"] = database["source_id"]
    else:
        # A nested page is not a database row: pointing knowledge_base at the
        # collection would make removal detection treat it as one.
        record["parent_page"] = parent[0]
        record["knowledge_base"] = f"page://{parent[0].partition(':')[2]}"
        record["knowledge_base_name"] = parent[1]
    return record


def page_change(
    record: dict[str, Any],
    source_id: str,
    live_title: str | None,
    live_version: str | None,
    live_hash: str | None,
) -> dict[str, Any] | None:
    kinds = []
    if live_title and live_title != record.get("title"):
        kinds.append("renamed")
    stored_hash = record.get("content_hash")
    if live_hash is not None:
        if stored_hash:
            # Body hash is authoritative: property-only edits (tags, status,
            # doc type) bump last_edited_time but not the body.
            if live_hash != stored_hash:
                kinds.append("content-changed")
        elif record.get("last_ingested_version") is None:
            # Registered but never ingested: surface it as pending review.
            kinds.append("new")
        elif live_version != record.get("last_ingested_version"):
            # Legacy record without a stored hash: fall back to the timestamp
            # comparison until the next acknowledge.
            kinds.append("content-changed")
    if not kinds:
        return None
    return {
        "source_id": source_id,
        "change": kinds,
        "scope": record.get("scope"),
        "title": live_title or record.get("title"),
        "latest_version_id": live_version,
        "content_hash": live_hash,
        "affected_pages": record.get("concepts", []),
    }


def plan(write_report: bool) -> dict[str, Any]:
    registry = read_registry()
    by_source = {record["source_id"]: record for record in notion_records(registry)}
    changes: list[dict[str, Any]] = []
    warnings: list[str] = []
    created: list[dict[str, Any]] = []
    handled: set[str] = set()

    for database in database_records(registry):
        if database.get("scope") == "excluded":
            continue
        database_source = database["source_id"]
        try:
            rows = query_data_source(data_source_id_for(database_source))
        except urllib.error.HTTPError as exc:
            if exc.code not in {403, 404}:
                raise
            changes.append(
                {
                    "source_id": database_source,
                    "change": ["inaccessible-or-deleted"],
                    "http_status": exc.code,
                    "title": database.get("title"),
                    "affected_pages": [],
                }
            )
            continue
        live: dict[str, dict[str, Any]] = {}
        for page in rows:
            if page.get("in_trash") or page.get("archived"):
                continue
            live[f"notion:{page['id']}"] = page

        # Breadth-first walk: each database row, then the pages it embeds.
        # Bodies are already fetched for hashing, so child discovery is free.
        queue: list[tuple[str, int, str | None, dict[str, Any] | None, tuple[str, str] | None]] = [
            (source_id, 0, page_title(page), page, None)
            for source_id, page in sorted(live.items())
        ]
        visited: set[str] = set()
        budget = int(database.get("max_pages", MAX_PAGES_PER_DATABASE))
        max_depth = int(database.get("expand_depth", MAX_CHILD_DEPTH))
        while queue:
            source_id, depth, title, row, parent = queue.pop(0)
            if source_id in visited:
                continue
            if len(visited) >= budget:
                warnings.append(
                    f"{database_source}: stopped after {budget} pages (max_pages)"
                )
                break
            visited.add(source_id)
            handled.add(source_id)
            record = by_source.get(source_id)
            try:
                body = fetch_body(source_id)
                live_hash = hash_body(body)
            except urllib.error.HTTPError as exc:
                if exc.code not in {403, 404}:
                    raise
                live_hash = None
                body = ""
            if depth < max_depth and body:
                for child_id, child_title in child_pages(body):
                    if child_id not in visited:
                        queue.append(
                            (
                                child_id,
                                depth + 1,
                                child_title,
                                None,
                                (source_id, page_title(row) if row else title or ""),
                            )
                        )
            if record is None:
                if row is None:
                    try:
                        row = retrieve_page(source_id)
                    except urllib.error.HTTPError as exc:
                        if exc.code not in {403, 404}:
                            raise
                        continue
                    title = page_title(row) or title
                display = (title or "(untitled)").strip() or "(untitled)"
                record = new_page_record(
                    source_id, display, row, database, parent=parent
                )
                by_source[source_id] = record
                created.append(record)
                changes.append(
                    {
                        "source_id": source_id,
                        "change": ["new"],
                        "scope": record["scope"],
                        "title": display,
                        "depth": depth,
                        "latest_version_id": record.get("latest_version_id"),
                        "affected_pages": [],
                    }
                )
                continue
            if record.get("scope") == "excluded":
                continue
            live_title = title or record.get("title")
            if row is not None:
                live_title = page_title(row) or live_title
            live_version = (row or {}).get("last_edited_time")
            change = page_change(record, source_id, live_title, live_version, live_hash)
            if change:
                change["depth"] = depth
                changes.append(change)
        for source_id, record in sorted(by_source.items()):
            if source_id in live or source_id in handled:
                continue
            if not record_belongs_to(record, database_source):
                continue
            handled.add(source_id)
            if record.get("scope") == "excluded":
                continue
            changes.append(
                {
                    "source_id": source_id,
                    "change": ["removed-from-database"],
                    "scope": record.get("scope"),
                    "title": record.get("title"),
                    "affected_pages": record.get("concepts", []),
                }
            )

    # Standalone page sources that are not covered by a database source.
    for source_id, record in sorted(by_source.items()):
        if source_id in handled or record.get("scope") == "excluded":
            continue
        try:
            page = retrieve_page(source_id)
        except urllib.error.HTTPError as exc:
            if exc.code not in {403, 404}:
                raise
            changes.append(
                {
                    "source_id": source_id,
                    "change": ["inaccessible-or-deleted"],
                    "http_status": exc.code,
                    "title": record.get("title"),
                    "affected_pages": record.get("concepts", []),
                }
            )
            continue
        try:
            live_hash = content_hash(source_id)
        except urllib.error.HTTPError as exc:
            if exc.code not in {403, 404}:
                raise
            live_hash = None
        change = page_change(
            record,
            source_id,
            page_title(page),
            page.get("last_edited_time"),
            live_hash,
        )
        if change:
            changes.append(change)

    if created:
        registry["sources"].extend(created)
        registry["generated_at"] = now()
        atomic_write_registry(registry)

    result = {
        "planned_at": now(),
        "provider": "notion",
        "api_version": API_VERSION,
        "changes": changes,
        "warnings": warnings,
        "change_count": len(changes),
    }
    if write_report:
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    return result


def validate_temporary_output(output: Path) -> Path:
    resolved = output.expanduser().resolve()
    temporary_roots = {
        Path(tempfile.gettempdir()).resolve(),
        Path("/tmp").resolve(),
        Path("/private/tmp").resolve(),
    }
    if not any(resolved == root or root in resolved.parents for root in temporary_roots):
        raise RuntimeError("Notion source exports must be written under a temporary directory")
    if resolved.exists():
        raise RuntimeError(f"refusing to overwrite existing export: {resolved}")
    return resolved


def export_source(source_id: str, output: Path) -> Path:
    records = {item["source_id"]: item for item in notion_records(read_registry())}
    if source_id not in records:
        raise RuntimeError(f"Notion source is not registered: {source_id}")
    resolved = validate_temporary_output(output)
    page = retrieve_page(source_id)
    payload = {
        "fetched_at": now(),
        "api_version": API_VERSION,
        "source_id": source_id,
        "page": page,
        "markdown_parts": fetch_markdown_parts(page_id_for(source_id)),
    }
    resolved.parent.mkdir(parents=True, exist_ok=True)
    with resolved.open("x") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return resolved


def acknowledge(source_ids: list[str]) -> None:
    build_graph()
    report = lint()
    if not report["ok"]:
        raise RuntimeError("lint failed; registry versions were not advanced")
    registry = read_registry()
    records = {item["source_id"]: item for item in registry["sources"]}
    wanted = []
    for source_id in source_ids:
        record = records.get(source_id)
        if not record or record.get("provider") != "notion":
            raise RuntimeError(f"Notion source is not registered: {source_id}")
        wanted.append(record)
    for record in wanted:
        page = retrieve_page(record["source_id"])
        version = page.get("last_edited_time")
        record["title"] = page_title(page) or record["title"]
        record["content_updated_at"] = version
        record["latest_version_id"] = version
        record["last_ingested_version"] = version
        record["content_hash"] = content_hash(record["source_id"])
        record["last_ingested_at"] = now()
        record["api_version"] = API_VERSION
    registry["generated_at"] = now()
    atomic_write_registry(registry)
    with (ROOT / "log.md").open("a") as handle:
        handle.write(f"\n- Acknowledged processed Notion versions: {', '.join(source_ids)}.\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    plan_parser = sub.add_parser("plan")
    plan_parser.add_argument("--write-report", action="store_true")
    export_parser = sub.add_parser("export")
    export_parser.add_argument("--source-id", required=True)
    export_parser.add_argument("--output", type=Path, required=True)
    acknowledge_parser = sub.add_parser("acknowledge")
    acknowledge_parser.add_argument("--source-id", action="append", required=True)
    args = parser.parse_args()
    try:
        if args.command == "plan":
            print(json.dumps(plan(args.write_report), ensure_ascii=False, indent=2))
        elif args.command == "export":
            output = export_source(args.source_id, args.output)
            print(f"wrote temporary Notion export: {output}")
        else:
            acknowledge(args.source_id)
            print(f"acknowledged {len(args.source_id)} Notion source versions")
        return 0
    except (RuntimeError, KeyError, urllib.error.URLError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
