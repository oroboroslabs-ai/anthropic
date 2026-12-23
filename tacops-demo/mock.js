/* TacOps static demo — per-browser API shim.
   No server, no network: every /api call is answered from localStorage.
   Each visitor gets their own instance; clearing site data resets it. */
(() => {
  "use strict";
  const KEY = "tacops.demo.v1";
  const now = Date.now();
  const pub = (h) => ("9ab3853a7b68c4d1e2f0" + String(h || "x")).slice(0, 22).toLowerCase();
  const iso = (m) => new Date(now - m * 60000).toISOString();

  const platforms = [
    { id: "facebook", name: "Facebook", note: "Native share opens Meta's own composer.", oauth_ready: false, missing: ["app id", "secret"], share: true },
    { id: "x", name: "X", note: "Native share opens X's composer.", oauth_ready: false, missing: ["api key"], share: true },
    { id: "google", name: "Google", note: "Google has no text-post intent; captions can be copied.", oauth_ready: false, missing: ["client id"], share: false },
    { id: "reddit", name: "Reddit", note: "Native share opens Reddit's submit page.", oauth_ready: false, missing: ["app id"], share: true },
    { id: "youtube", name: "YouTube", note: "Video links embed inline; uploads are out of scope.", oauth_ready: false, missing: ["api key"], share: false },
    { id: "instagram", name: "Instagram", note: "No text intent; copy the caption.", oauth_ready: false, missing: ["app id"], share: false },
    { id: "linkedin", name: "LinkedIn", note: "Native share opens LinkedIn's composer.", oauth_ready: false, missing: ["client id"], share: true },
    { id: "tiktok", name: "TikTok", note: "Video links embed inline; uploads are out of scope.", oauth_ready: false, missing: ["client key"], share: false }
  ];

  const seed = () => ({
    identities: [{ handle: "architect", public: pub("architect"), x25519_public: pub("architect") }],
    groups: [
      { id: "tacops", name: "TacOps", policy: { join: "open" }, vault: { ready: true, members: 1, epoch: 1 } },
      { id: "commons", name: "the commons", policy: { join: "open" }, vault: { ready: true, members: 2, epoch: 1 } }
    ],
    events: {
      tacops: [
        { seq: 1, type: "post", author: pub("architect"), ts: iso(180), payload: { text: "Post locally in t/TacOps — same look, encrypted inside the group.", platforms: [], encrypted: true } },
        { seq: 2, type: "post", author: pub("architect"), ts: iso(120), payload: { text: "The group owns its keys. The relay carries ciphertext only.", platforms: ["x", "reddit"], encrypted: true } },
        { seq: 3, type: "post", author: pub("architect"), ts: iso(20), payload: { text: "Welcome to the demo. Everything here stays in this browser.", platforms: [], encrypted: false } }
      ],
      commons: [
        { seq: 1, type: "post", author: pub("waike"), ts: iso(240), payload: { text: "Signed group post: the feed is the group's memory, not the platform's.", platforms: [], encrypted: false } },
        { seq: 2, type: "post", author: pub("architect"), ts: iso(90), payload: { text: "Local post ≠ platform post. Native share is opt-in, per post.", platforms: ["linkedin"], encrypted: true } }
      ]
    }
  });

  let db;
  try { db = JSON.parse(localStorage.getItem(KEY)) || seed(); } catch { db = seed(); }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(db)); } catch {} };
  if (!localStorage.getItem(KEY)) save();

  const json = (obj, status = 200) =>
    new Response(JSON.stringify(obj), { status, headers: { "Content-Type": "application/json" } });
  const fail = (msg, status = 400) => json({ ok: false, error: msg }, status);
  const list = () => db.groups.map((g) => ({ ...g, events: (db.events[g.id] || []).length }));

  async function route(path, init) {
    const m = String(init.method || "GET").toUpperCase();
    let body = {};
    try { body = init.body ? JSON.parse(init.body) : {}; } catch {}

    if (path === "/api/platforms") return json({ ok: true, platforms });
    if (path === "/api/state") return json({ ok: true, identities: db.identities, groups: list() });
    if (path === "/api/groups" && m === "GET") return json({ ok: true, groups: list() });
    if (path === "/api/groups" && m === "POST") {
      const name = String(body.name || "").trim();
      if (!name) return fail("name required");
      let id = name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "group";
      while (db.groups.some((g) => g.id === id)) id += "-2";
      db.groups.push({ id, name, policy: { join: "open" }, vault: { ready: true, members: 1, epoch: 1 } });
      db.events[id] = [];
      save();
      return json({ ok: true, group: { id, name } });
    }
    if (path === "/api/identity" && m === "POST") {
      const h = String(body.handle || "").trim().toLowerCase();
      if (!h) return fail("handle required");
      if (!db.identities.some((i) => i.handle === h)) {
        db.identities.push({ handle: h, public: pub(h), x25519_public: pub(h) });
        save();
      }
      return json({ ok: true });
    }
    if (path === "/api/relay/health") return json({ ok: false, error: "demo: no relay" });
    if (path === "/api/agent/draft") return json({ ok: true, text: "Draft (demo): " + String(body.text || "") });

    let m2 = path.match(/^\/api\/groups\/([^/]+)$/);
    if (m2 && m === "GET") {
      const gid = decodeURIComponent(m2[1]);
      const g = db.groups.find((x) => x.id === gid);
      if (!g) return fail("no such group", 404);
      return json({
        ok: true,
        group: { id: g.id, name: g.name, policy: g.policy },
        events: db.events[gid] || [],
        vault: { fingerprint: "92d4f5f2c1b1d0765e4b2d6c8f9a0b1c", epoch: g.vault?.epoch || 1, members: g.vault?.members || 1 }
      });
    }
    m2 = path.match(/^\/api\/groups\/([^/]+)\/(post|join|remove|rotate|relay\/sync)$/);
    if (m2) {
      const gid = decodeURIComponent(m2[1]);
      const act = m2[2];
      const g = db.groups.find((x) => x.id === gid);
      if (!g) return fail("no such group", 404);
      if (act === "post") {
        const text = String(body.text || "").trim();
        if (!text) return fail("text required");
        const seq = (db.events[gid] || []).length + 1;
        db.events[gid].push({
          seq, type: "post", author: pub(body.handle || "architect"),
          ts: new Date().toISOString(),
          payload: { text, platforms: body.platforms || [], encrypted: true }
        });
        save();
        return json({ ok: true, seq });
      }
      if (act === "join") {
        g.vault = { ready: true, members: (g.vault?.members || 1) + 1, epoch: g.vault?.epoch || 1 };
        save();
        return json({ ok: true });
      }
      if (act === "rotate") {
        g.vault = { ...(g.vault || {}), ready: true, epoch: (g.vault?.epoch || 1) + 1 };
        save();
        return json({ ok: true, vault: { epoch: g.vault.epoch } });
      }
      if (act === "remove") {
        db.groups = db.groups.filter((x) => x.id !== gid);
        delete db.events[gid];
        save();
        return json({ ok: true });
      }
      if (act === "relay/sync") return json({ ok: true, status: "demo: relay offline" });
    }
    return fail("demo endpoint not implemented: " + path, 404);
  }

  const realFetch = window.fetch.bind(window);
  window.fetch = async (input, init) => {
    try {
      const raw = typeof input === "string" ? input : (input && input.url) || "";
      const u = new URL(raw, location.origin);
      if (u.origin === location.origin && u.pathname.startsWith("/api/")) {
        return await route(u.pathname + u.search, init || {});
      }
    } catch {}
    return realFetch(input, init);
  };
})();
