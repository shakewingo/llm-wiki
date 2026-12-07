#!/usr/bin/env node
/**
 * Export the *public* LLM-Wiki snapshot consumed by shakewingo.github.io.
 *
 * The publication rule lives here and only here — derived from
 * `sources/registry.json`, the same registry the sync pipeline maintains:
 *
 *   a page is published iff every source it cites is tracked with
 *   scope "core" or "reference" (and has not been vetoed with publish:false).
 *
 * `excluded`, `unreviewed`, `project-evidence` and `container` records never
 * reach the site, so the public graph can only shrink through an explicit
 * registry decision, never through a second list maintained elsewhere.
 *
 * Output: generated/site/llm-wiki.json (committed with the repo, so the site
 * repo can also pull it from GitHub instead of a local clone).
 */
import fs from "node:fs/promises";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const GRAPH = path.join(ROOT, "generated/graph.json");
const REGISTRY = path.join(ROOT, "sources/registry.json");
const OUTPUT = path.join(ROOT, "generated/site/llm-wiki.json");
const PUBLISHED_SCOPES = new Set(["core", "reference"]);

function git(...args) {
  return execFileSync("git", args, { cwd: ROOT, encoding: "utf8" }).trim();
}

function publishable(source) {
  if (!source) return false;
  if (source.publish === false) return false;
  return PUBLISHED_SCOPES.has(source.scope);
}

// Notion rows all share the knowledge-base name "Docs"; their own title is the
// meaningful label. Yuque books use the book name as-is.
function labelOf(source) {
  if (source.provider === "notion") return source.title || source.knowledge_base_name;
  return source.knowledge_base_name || source.provider;
}

function bareId(value) {
  return (value || "").replaceAll("-", "").toLowerCase();
}

function assertPublicSourceLinks(body, published) {
  const notionIds = new Set(
    published.filter((s) => s.provider === "notion").map((s) => bareId(s.source_id.slice("notion:".length))),
  );
  const yuqueBooks = published
    .filter((s) => s.provider === "yuque")
    .map((s) => s.knowledge_base)
    .filter(Boolean);
  for (const [raw] of body.matchAll(/https?:\/\/[^\s)>\]]+/g)) {
    const url = new URL(raw);
    const host = url.hostname.toLowerCase();
    if (["notion.so", "notion.site", "notion.com"].some(
      (domain) => host === domain || host.endsWith(`.${domain}`),
    )) {
      const pageId = url.pathname.replace(/\/$/, "").split("/").pop()
        ?.match(/(?:^|-)([a-f0-9]{32}|[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12})$/i)?.[1];
      if (!pageId || !notionIds.has(bareId(pageId))) {
        throw new Error(`Unapproved Notion source link in export: ${raw}`);
      }
    }
    if ((host === "yuque.com" || host.endsWith(".yuque.com")) &&
        !yuqueBooks.some((book) => url.pathname.startsWith(`/${book}/`))) {
      throw new Error(`Unapproved Yuque source link in export: ${raw}`);
    }
  }
}

function rewriteNoteLinks(body, notePath, paths, publicIds) {
  return body.replace(/\[([^\]]+)\]\(([^\s)]+\.md)(#[^)]*)?\)/g,
    (_, label, relative) => {
      const target = paths.get(path.posix.normalize(
        path.posix.join(path.posix.dirname(notePath), relative),
      ));
      if (!target) throw new Error(`Unresolved note link in ${notePath}: ${relative}`);
      return publicIds.has(target) ? `[${label}](/garden/#${target})` : label;
    });
}

const graph = JSON.parse(await fs.readFile(GRAPH, "utf8"));
if (graph.schema_version !== 2) throw new Error("Unsupported wiki graph schema");
const registry = JSON.parse(await fs.readFile(REGISTRY, "utf8"));
const bySourceId = new Map(registry.sources.map((s) => [s.source_id, s]));
if (bySourceId.size !== registry.sources.length) throw new Error("Duplicate source IDs");

const published = registry.sources.filter(publishable);
const publishedIds = new Set(published.map((s) => s.source_id));
const publicNodes = graph.nodes.filter(
  (node) => Array.isArray(node.sources) && node.sources.length > 0 &&
    node.sources.every((id) => publishedIds.has(id)),
);
if (!publicNodes.length) throw new Error("No notes match the registry publication rule");

const paths = new Map(graph.nodes.map((n) => [n.path, n.id]));
const ids = new Set(graph.nodes.map((n) => n.id));
if (ids.size !== graph.nodes.length) throw new Error("Duplicate wiki IDs");
const publicIds = new Set(publicNodes.map((n) => n.id));

const labels = new Map();
for (const source of published) labels.set(source.source_id, labelOf(source));
const knowledgeBases = [...new Set(publicNodes.flatMap((n) => n.sources.map((id) => labels.get(id))))]
  .filter(Boolean)
  .sort();

const nodes = await Promise.all(publicNodes.map(async (n, index) => {
  if (!/^[a-z0-9-]+$/.test(n.id) ||
      !/^wiki\/(concepts|maps|comparisons|interview)\/[a-z0-9-]+\.md$/.test(n.path)) {
    throw new Error("Invalid wiki path or ID");
  }
  let body = (await fs.readFile(path.join(ROOT, n.path), "utf8"))
    .replace(/^---\r?\n[\s\S]*?\r?\n---\s*/, "")
    .replace(/<!-- BEGIN GENERATED OBSIDIAN LINKS -->[\s\S]*?<!-- END GENERATED OBSIDIAN LINKS -->/g, "")
    .replace(/^# .+\r?\n/, "")
    .trim();
  assertPublicSourceLinks(body, published);
  body = rewriteNoteLinks(body, n.path, paths, publicIds);
  const summary = body
    .split(/\n\s*\n/)
    .find((p) => !/^(#|[-*] |\d+\. )/.test(p))
    ?.replace(/\[([^\]]+)\]\([^)]*\)/g, "$1")
    .replace(/\s+/g, " ")
    .trim() ?? "";
  const angle = index * 2.3999632297;
  const radius = 40 + 290 * Math.sqrt(index / publicNodes.length);
  return {
    id: n.id,
    title: n.title,
    type: n.type,
    domains: n.domains,
    aliases: n.aliases,
    knowledgeBases: [...new Set(n.sources.map((id) => labels.get(id)))].filter(Boolean).sort(),
    summary,
    body,
    x: 600 + Math.cos(angle) * radius * 1.4,
    y: 400 + Math.sin(angle) * radius,
  };
}));

const edges = graph.edges.flatMap((e) => {
  if (!ids.has(e.source) || !ids.has(e.target)) throw new Error("Unresolved graph edge");
  return publicIds.has(e.source) && publicIds.has(e.target)
    ? [{ source: e.source, target: e.target, type: e.type }]
    : [];
});

// Deterministic layout computed once on export: no continuous motion in the browser.
const byId = new Map(nodes.map((n, i) => [n.id, i]));
for (let step = 0; step < 360; step++) {
  const force = nodes.map((n) => ({ x: (600 - n.x) * 0.005, y: (400 - n.y) * 0.005 }));
  for (let a = 0; a < nodes.length; a++) {
    for (let b = a + 1; b < nodes.length; b++) {
      const dx = nodes[a].x - nodes[b].x;
      const dy = nodes[a].y - nodes[b].y;
      const d2 = Math.max(64, dx * dx + dy * dy);
      const amount = 6000 / (d2 * Math.sqrt(d2));
      force[a].x += dx * amount;
      force[a].y += dy * amount;
      force[b].x -= dx * amount;
      force[b].y -= dy * amount;
    }
  }
  for (const edge of edges) {
    const a = byId.get(edge.source);
    const b = byId.get(edge.target);
    const dx = nodes[b].x - nodes[a].x;
    const dy = nodes[b].y - nodes[a].y;
    const d = Math.max(1, Math.hypot(dx, dy));
    const amount = ((d - 95) * 0.015) / d;
    force[a].x += dx * amount;
    force[a].y += dy * amount;
    force[b].x -= dx * amount;
    force[b].y -= dy * amount;
  }
  const cooling = 1 - step / 430;
  nodes.forEach((n, i) => {
    n.x += Math.max(-12, Math.min(12, force[i].x)) * cooling;
    n.y += Math.max(-12, Math.min(12, force[i].y)) * cooling;
  });
}
const minX = Math.min(...nodes.map((n) => n.x));
const maxX = Math.max(...nodes.map((n) => n.x));
const minY = Math.min(...nodes.map((n) => n.y));
const maxY = Math.max(...nodes.map((n) => n.y));
nodes.forEach((n) => {
  n.x = Math.round(90 + ((n.x - minX) / (maxX - minX || 1)) * 910);
  n.y = Math.round(80 + ((n.y - minY) / (maxY - minY || 1)) * 640);
});

// Publish the last commit that actually changed wiki content, never HEAD:
// daily_check.sh commits derived artifacts too, so HEAD would drift every run
// and force a pointless site commit + deploy each day.
const contentCommit = git("log", "-1", "--format=%H", "--",
  "wiki", "generated/graph.json", "sources/registry.json") || git("rev-parse", "HEAD");

const data = {
  schemaVersion: 1,
  knowledgeBases,
  repository: "https://github.com/shakewingo/llm-wiki",
  commit: contentCommit,
  updatedAt: git("log", "-1", "--format=%cI", "--", "wiki", "generated/graph.json", "sources/registry.json"),
  // Which sources a note body may cite. Structural only — unique providers /
  // namespaces, no titles, URLs, registry paths or private records.
  publishedSources: [...new Map(published.map((s) => {
    const entry = s.provider === "notion"
      ? { provider: "notion", pageId: bareId(s.source_id.slice("notion:".length)) }
      : { provider: s.provider, knowledgeBase: s.knowledge_base ?? null };
    return [`${entry.provider}:${entry.pageId ?? entry.knowledgeBase}`, entry];
  })).values()],
  nodes,
  edges,
};

await fs.mkdir(path.dirname(OUTPUT), { recursive: true });
await fs.writeFile(`${OUTPUT}.tmp`, `${JSON.stringify(data, null, 2)}\n`);
await fs.rename(`${OUTPUT}.tmp`, OUTPUT);
console.log(
  `site export: ${nodes.length} notes (${graph.nodes.length - nodes.length} excluded by registry scope), ` +
  `${edges.length} relationships, ${knowledgeBases.length} knowledge bases, commit ${data.commit.slice(0, 7)} — ${path.relative(ROOT, OUTPUT)}`,
);
