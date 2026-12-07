#!/usr/bin/env bash
# LLM Wiki daily check wrapper
# 1. Reads YUQUE_API_KEY and NOTION_API_KEY from the process environment.
# 2. Runs both provider sync plans and prints their JSON to stdout.
# 3. Refreshes generated/graph.json and the public site snapshot
#    (generated/site/llm-wiki.json), then commits and pushes local changes
#    to the private GitHub repo shakewingo/llm-wiki.
# 4. Publishes the same snapshot to the personal site repo, which redeploys
#    shakewingo.github.io/garden/ via its own GitHub Actions workflow.
#
# This script NEVER applies wiki content changes on its own — it only
# reports the sync plan, refreshes derived artifacts, and syncs
# already-committed/staged local changes to the remotes. Content updates
# always require explicit user approval performed interactively (editing
# pages, running wiki_tools.py, then the matching provider's `acknowledge`
# command).
set -euo pipefail

cd "$(dirname "$0")/.."

: "${YUQUE_API_KEY:?YUQUE_API_KEY must be exported in the scheduler environment}"
: "${NOTION_API_KEY:?NOTION_API_KEY must be exported in the scheduler environment}"

echo "=== Yuque sync plan ==="
python3 scripts/sync_yuque.py plan

echo "=== Notion sync plan ==="
python3 scripts/sync_notion.py plan

echo "=== graph refresh ==="
if ! python3 scripts/wiki_tools.py graph; then
    echo "graph: FAILED — site export will use the existing generated/graph.json"
fi

echo "=== site export ==="
if ! node scripts/export_site.mjs; then
    echo "site-export: FAILED — site snapshot not refreshed"
fi

echo "=== git sync ==="
if [ -n "$(git status --porcelain)" ]; then
    git add -A
    git commit -m "chore: daily wiki sync $(date -u +%Y-%m-%dT%H:%M:%SZ)" >/dev/null
    git push origin main 2>/dev/null
    echo "pushed: local changes committed and pushed to origin/main"
else
    # Still push in case a prior commit exists locally but wasn't pushed.
    LOCAL=$(git rev-parse main)
    REMOTE=$(git rev-parse origin/main 2>/dev/null || echo "")
    if [ "$LOCAL" != "$REMOTE" ]; then
        git push origin main 2>/dev/null
        echo "pushed: local main was ahead of origin/main"
    else
        echo "no-op: no local changes, nothing to push"
    fi
fi

echo "=== site sync ==="
if ! bash scripts/sync_site.sh; then
    echo "site-sync: FAILED (see output above)"
fi
