#!/usr/bin/env node
// agent2api-search-fetch CLI: search + fetch via agent2api (v1.3.0)
// Env: A2API_WEBSEARCH_API_KEY (required)

const BASE = 'https://agent2api.hq.sxl.net/skill/web-search';

function loadKey() {
  const k = process.env.A2API_WEBSEARCH_API_KEY;
  return k ? k.trim() : null;
}

async function api(endpoint, body) {
  const key = loadKey();
  if (!key) {
    console.error('No API key: set A2API_WEBSEARCH_API_KEY');
    process.exit(2);
  }
  const res = await fetch(`${BASE}/${endpoint}`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const text = await res.text();
  let data;
  try { data = JSON.parse(text); } catch {
    console.error(`HTTP ${res.status} (non-JSON): ${text.slice(0, 300)}`);
    process.exit(1);
  }
  if (!res.ok) {
    console.error(`HTTP ${res.status}: ${JSON.stringify(data).slice(0, 300)}`);
    process.exit(1);
  }
  return data;
}

function usage() {
  console.error('Usage:\n  web.mjs search "query 1" ["query 2" ...]   # 1-10 queries\n  web.mjs fetch <url> [<url> ...]');
  process.exit(64);
}

const [, , cmd, ...args] = process.argv;
if (cmd === 'search') {
  if (!args.length) usage();
  const data = await api('search', { queries: args.slice(0, 10) });
  for (const s of data.searches ?? []) {
    console.log(`## ${s.query}`);
    for (const r of s.results ?? []) {
      console.log(`[${r.number}] ${r.title}\n    ${r.url}\n    ${(r.content || '').replace(/\s+/g, ' ').slice(0, 400)}\n`);
    }
  }
} else if (cmd === 'fetch') {
  if (!args.length) usage();
  const data = await api('fetch', { urls: args });
  for (const p of data.pages ?? []) {
    console.log(`## [${p.number}] ${p.title} — ${p.url}`);
    console.log(((p.content || '(empty)') + '\n').slice(0, 10000));
  }
} else {
  usage();
}
