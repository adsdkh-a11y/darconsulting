#!/usr/bin/env node
// Cross-account access check for the VIVIA Base44 app (closed test, point F).
//
// Needs TWO test accounts that you created yourself (sign up, verify, accept the consent screen).
// Take each account's token from the browser: sign in, open the console and run
//   localStorage.getItem("base44_access_token")
// Then:
//   APP_ID=6ac8acfbbe067aec5260f40f BASE=https://viviameglio.base44.app \
//   TOKEN_A=... TOKEN_B=... node base44-rls-check.mjs
//
// For every entity A creates one record. Then B and an anonymous caller try to list it, read it,
// change it and delete it. The records A created are removed at the end. Use fictitious data only.
// The script never prints tokens and writes nothing but these test records.

const { APP_ID, BASE, TOKEN_A, TOKEN_B } = process.env;
if (!APP_ID || !BASE || !TOKEN_A || !TOKEN_B) {
  console.error("Set APP_ID, BASE, TOKEN_A and TOKEN_B.");
  process.exit(2);
}

// private: only the creator may read, change and delete.
// public: anyone may read; only the creator (or an admin) may change or delete.
const PRIVATE = {
  CheckIn: { entry_date: "2026-01-01", pain: 1 },
  MemoryItem: { type: "symptom", title: "rls-test" },
  Consent: { analytics: false },
  ConsentLog: { event: "given", at: "2026-01-01T00:00:00Z" },
  EmergencyCard: { full_name: "RLS Test" },
  Reminder: { kind: "checkin", time: "09:00" },
  Medication: { name: "rls-test" },
  DoseLog: { medication_id: "x", entry_date: "2026-01-01" },
  LabResult: { name: "rls-test", test_date: "2026-01-01" },
  Appointment: { title: "rls-test", date: "2026-01-01" },
  StomaProfile: {},
  StomaLog: { entry_date: "2026-01-01" },
  StomaSupply: { name: "rls-test" },
  TravelPlan: { destination: "rls-test" },
  CareSummary: { share_token: "rls-test" },
  DocUpload: { file_name: "rls-test" },
  DeviceReading: { device: "rls-test", date: "2026-01-01" }
};
const PUBLIC = {
  PlaceReview: { place_id: "rls-test", rating: 3 },
  PlaceSuggestion: { name: "rls-test", lat: 45, lng: 9 },
  CommunityPost: { alias: "rls", text: "rls-test" },
  CommunityReply: { post_id: "x", alias: "rls", text: "rls-test" }
};

const api = async (token, method, path, body) => {
  const res = await fetch(`${BASE}/api/apps/${APP_ID}/entities/${path}`, {
    method,
    headers: { "X-App-Id": APP_ID, "Content-Type": "application/json", ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: body ? JSON.stringify(body) : undefined
  });
  const text = await res.text();
  let json = null;
  try { json = JSON.parse(text); } catch { /* not json */ }
  return { status: res.status, json };
};
const rowsOf = (json) => (Array.isArray(json) ? json : json?.items || []);

const results = [];
const check = (entity, who, what, ok, detail = "") => results.push({ entity, who, what, ok, detail });
const created = [];

for (const [entity, data] of Object.entries({ ...PRIVATE, ...PUBLIC })) {
  const isPublic = entity in PUBLIC;
  const make = await api(TOKEN_A, "POST", entity, data);
  if (make.status >= 300 || !make.json?.id) {
    check(entity, "A", "create", false, `status ${make.status}`);
    continue;
  }
  const id = make.json.id;
  created.push([entity, id]);

  for (const [who, token] of [["B", TOKEN_B], ["anon", null]]) {
    const list = await api(token, "GET", `${entity}?limit=500`);
    const seen = rowsOf(list.json).some((r) => r.id === id);
    check(entity, who, "list does not show A's record", isPublic ? true : !seen, isPublic ? "public by design" : seen ? "LEAK" : "");
    const one = await api(token, "GET", `${entity}/${id}`);
    const readable = one.status < 300 && one.json?.id === id;
    check(entity, who, "direct read of A's record", isPublic ? true : !readable, isPublic ? "public by design" : readable ? "LEAK" : `status ${one.status}`);
    const upd = await api(token, "PUT", `${entity}/${id}`, { description: "tampered" });
    check(entity, who, "update of A's record is refused", upd.status >= 400, `status ${upd.status}`);
    const del = await api(token, "DELETE", `${entity}/${id}`);
    check(entity, who, "delete of A's record is refused", del.status >= 400, `status ${del.status}`);
  }
  const still = await api(TOKEN_A, "GET", `${entity}/${id}`);
  check(entity, "A", "own record still intact", still.status < 300 && still.json?.description !== "tampered", `status ${still.status}`);
}

for (const [entity, id] of created) await api(TOKEN_A, "DELETE", `${entity}/${id}`);

const bad = results.filter((r) => !r.ok);
for (const r of results) console.log(`${r.ok ? "PASS" : "FAIL"}  ${r.entity.padEnd(16)} ${r.who.padEnd(5)} ${r.what}${r.detail ? "  [" + r.detail + "]" : ""}`);
console.log(`\n${results.length - bad.length}/${results.length} checks passed${bad.length ? `, ${bad.length} FAILED` : ""}`);
process.exit(bad.length ? 1 : 0);
