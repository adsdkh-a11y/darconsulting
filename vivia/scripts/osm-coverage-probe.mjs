#!/usr/bin/env node
// Coverage probe for the bathroom map: how much OpenStreetMap data exists around a point.
// Usage:  node osm-coverage-probe.mjs '["Milano","centro Duomo",45.4642,9.19]'
// Optional 5th item selects queries: "A" toilets, "B" places that may have a bathroom, "C" named eateries.
// Counts what is in the map (not what exists on the ground), within 1500 m, once, from public Overpass mirrors.
// Mirrors are often busy: a missing answer is printed as "n/d", never as zero.
const MIRRORS = ["https://overpass-api.de/api/interpreter", "https://lz4.overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter", "https://overpass.kumi.systems/api/interpreter", "https://overpass.openstreetmap.fr/api/interpreter", "https://overpass.osm.jp/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter"];
const R = 1500;
async function run(query, ms = 16000) {
  for (let attempt = 0; attempt < 3; attempt++) {
    const ctl = new AbortController(); const t = setTimeout(() => ctl.abort(), ms);
    try {
      const res = await Promise.any(MIRRORS.map(async (m) => {
        const r = await fetch(m, { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded", "User-Agent": "VIVIA coverage probe (research)" }, body: "data=" + encodeURIComponent(query), signal: ctl.signal });
        if (!r.ok) throw new Error(String(r.status));
        const j = await r.json(); if (!Array.isArray(j.elements)) throw new Error("bad"); return j.elements;
      }));
      ctl.abort(); clearTimeout(t); return res;
    } catch (e) { clearTimeout(t); await new Promise((r) => setTimeout(r, 1500)); }
  }
  return null;
}
const A = (la, ln) => `[out:json][timeout:20];nwr["amenity"="toilets"](around:${R},${la},${ln});out tags 500;`;
const B = (la, ln) => `[out:json][timeout:20];(nwr["shop"~"^(mall|department_store|supermarket)$"](around:${R},${la},${ln});nwr["amenity"~"^(fuel|library|townhall|cinema|theatre|food_court)$"]["name"](around:${R},${la},${ln});nwr["railway"="station"]["name"](around:${R},${la},${ln}););out tags 500;`;
const C = (la, ln) => `[out:json][timeout:20];nwr["amenity"~"^(restaurant|cafe|fast_food|bar)$"]["name"](around:${R},${la},${ln});out count;`;
const [city, label, lat, lng, only] = JSON.parse(process.argv[2]);
const n = (arr, f) => arr.filter(f).length;
const out = { city, label };
if (!only || only.includes("A")) { const a = await run(A(lat, lng)); if (a) { out.toilets = a.length; out.named = n(a, (e) => e.tags && e.tags.name); out.hours = n(a, (e) => e.tags && e.tags.opening_hours); out.wheelchair = n(a, (e) => e.tags && e.tags.wheelchair); out.feeTag = n(a, (e) => e.tags && e.tags.fee); } else out.toilets = "n/d"; await new Promise((r) => setTimeout(r, 600)); }
if (!only || only.includes("B")) { const b = await run(B(lat, lng)); if (b) { out.likelyVenues = b.length; out.toiletsYes = n(b, (e) => e.tags && e.tags.toilets === "yes"); } else out.likelyVenues = "n/d"; await new Promise((r) => setTimeout(r, 600)); }
if (!only || only.includes("C")) { const c = await run(C(lat, lng)); if (c) { const cnt = c.find((e) => e.type === "count"); out.eateries = cnt && cnt.tags ? Number(cnt.tags.total) : "n/d"; } else out.eateries = "n/d"; }
console.log(JSON.stringify(out));
