#!/usr/bin/env bash
# Refresh the public LLM-Wiki snapshot embedded in the personal site repo
# (Next.js static export, published by GitHub Pages from master).
#
# 1. Re-export the public subset from sources/registry.json
#    (scripts/export_site.mjs writes generated/site/llm-wiki.json).
# 2. Fast-forward the site repo and copy the artifact into
#    quest-blog/src/data/llm-wiki.json — the site holds no filtering rule.
# 3. Validate with the site's own structural test.
# 4. Commit + push only that data file. The push to master triggers
#    .github/workflows/deploy.yml, which rebuilds and deploys the site.
#
# Exits 0 with a "no-op" line when the snapshot is already current; exits
# non-zero (publishing nothing) when the export or the validation fails.
set -euo pipefail

export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin:$PATH"

WIKI_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SITE_DIR="${SITE_DIR:-/home/easyvps/shakewingo.github.io}"
PROJECT="$SITE_DIR/quest-blog"
DATA_REL="quest-blog/src/data/llm-wiki.json"

if [ ! -d "$SITE_DIR/.git" ]; then
    echo "site-sync: skipped (no git repo at $SITE_DIR)"
    exit 0
fi
if [ ! -f "$PROJECT/scripts/sync-wiki.mjs" ]; then
    echo "site-sync: skipped ($PROJECT/scripts/sync-wiki.mjs missing)"
    exit 0
fi

cd "$SITE_DIR"
if [ -n "$(git status --porcelain)" ]; then
    echo "site-sync: skipped (uncommitted changes in $SITE_DIR)"
    git status --short | head -5
    exit 0
fi

git fetch --quiet origin master
git checkout --quiet master
if ! git pull --ff-only --quiet origin master; then
    echo "site-sync: skipped (local master diverged from origin/master)"
    exit 0
fi

node "$WIKI_DIR/scripts/export_site.mjs"
node "$PROJECT/scripts/sync-wiki.mjs" --repo "$WIKI_DIR"

if git diff --quiet -- "$DATA_REL"; then
    echo "site-sync: no-op (snapshot already current)"
    exit 0
fi

if ! node "$PROJECT/scripts/test-wiki.mjs"; then
    # Leave the regenerated file in place for inspection but never publish it.
    echo "site-sync: validation FAILED — snapshot not committed or pushed"
    exit 1
fi

git add "$DATA_REL"
git commit --quiet -m "chore: sync llm-wiki snapshot $(date -u +%Y-%m-%dT%H:%M:%SZ)"
git push --quiet origin master
echo "site-sync: pushed $DATA_REL to shakewingo.github.io master ($(git rev-parse --short HEAD))"
