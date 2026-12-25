// Second evaluator, Node.js built-ins only. Proofs are checked recursively, not with the RFC 9162 loop.
import { createHash, createPublicKey, verify } from "node:crypto";
import { readFileSync } from "node:fs";

const load = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url), "utf8"));
const given = process.argv[2] ? JSON.parse(readFileSync(process.argv[2], "utf8")) : {};
const meta = given.cases ?? load("cases.json"), art = given.artifacts ?? load("data/artifacts.json");
const reading = given.reading ?? {};
const H = (...parts) => createHash("sha256").update(Buffer.concat(parts.map((p) => Buffer.from(p)))).digest();
const node = (l, r) => H([1], l, r);
const hex = (s) => Buffer.from(s, "hex");
const pow = (n) => { let k = 1; while (k * 2 < n) k *= 2; return k; };
const b64 = (s) => {
  const raw = Buffer.from(s, "base64");
  if (raw.toString("base64") !== s) throw new Error("non-canonical base64");
  return raw;
};
const edVerify = (pub, sig, msg) => verify(null, Buffer.from(msg),
  createPublicKey({ key: { kty: "OKP", crv: "Ed25519", x: Buffer.from(pub).toString("base64url") }, format: "jwk" }), sig);

const vkey = (text, type) => {
  const cut = text.lastIndexOf("+", text.length - 45), at = text.lastIndexOf("+", cut - 1);
  const name = text.slice(0, at), id = text.slice(at + 1, cut), raw = b64(text.slice(cut + 1));
  if (raw[0] !== type || raw.length !== 33 || H(`${name}\n`, raw).subarray(0, 4).toString("hex") !== id) throw new Error("bad vkey");
  return { text, tag: `${name} ${id}`, pub: raw.subarray(1) };
};

function rootFromPath(i, n, leaf, path) {
  if (n === 1) return path.length ? null : leaf;
  if (!path.length) return null;
  const k = pow(n), side = path.at(-1), rest = path.slice(0, -1);
  const sub = i < k ? rootFromPath(i, k, leaf, rest) : rootFromPath(i - k, n - k, leaf, rest);
  return sub && (i < k ? node(sub, side) : node(side, sub));
}
function rootsFromProof(m, n, proof, oldRoot, whole = true) {
  if (m === n) {
    if (whole) return proof.length ? null : [oldRoot, oldRoot];
    return proof.length === 1 ? [proof[0], proof[0]] : null;
  }
  if (!proof.length) return null;
  const k = pow(n), side = proof.at(-1), rest = proof.slice(0, -1);
  const r = m <= k ? rootsFromProof(m, k, rest, oldRoot, whole) : rootsFromProof(m - k, n - k, rest, oldRoot, false);
  return r && (m <= k ? [r[0], node(r[1], side)] : [node(side, r[0]), node(side, r[1])]);
}

function readNote(note, logKeys, witness) {
  const cut = note.lastIndexOf("\n\n") + 1, text = note.slice(0, cut), [origin, size, root] = text.split("\n");
  const n = { text, origin, size: Number(size), root: b64(root), log: "unknown_key", signer: null, cosig: "missing", time: null };
  for (const line of note.slice(cut + 1).trimEnd().split("\n")) {
    const [, name, body] = /^\u2014 (\S+) (\S+)$/.exec(line), raw = b64(body), tag = `${name} ${raw.subarray(0, 4).toString("hex")}`;
    const lk = logKeys.find((k) => k.tag === tag);
    if (lk) {
      const ok = edVerify(lk.pub, raw.subarray(4), text);
      n.log = ok ? "valid" : "invalid"; n.signer = ok ? lk : null;
    } else if (tag === witness.tag) {
      n.time = Number(raw.readBigUInt64BE(4));
      n.cosig = edVerify(witness.pub, raw.subarray(12), `cosignature/v1\ntime ${n.time}\n${text}`) ? "valid" : "invalid";
    }
  }
  return n;
}

function recordStatus(n, records, pinned, logKeys) {
  if (n.log !== "valid") return "key_unavailable";
  const about = records.map((r) => ({ ...r, claim: JSON.parse(r.body) }))
    .filter((r) => edVerify(hex(r.signer), b64(r.signature), "VSO-TEST log key record v0\0" + r.body))
    .filter(({ claim }) => claim.origin === n.origin && claim.log_vkey === n.signer.text)
    .filter(({ claim }) => claim.scope.kind === "interval" || claim.scope.note_sha256 === H(n.text).toString("hex"));
  const judge = ({ claim: { scope } }) => {
    if (scope.kind === "checkpoint") return "covers";
    const from = scope.from ?? -Infinity, to = scope.to ?? Infinity;
    if (n.time < from) return "contradicts";
    if (n.time >= to) return "not_shown";
    return from === -Infinity ? "covers" : "open";
  };
  const seen = about.filter((r) => pinned.includes(r.signer)).map(judge);
  const first = ["contradicts", "covers", "open", "not_shown"].find((s) => seen.includes(s));
  return first ?? (about.some((r) => logKeys.some((k) => k.pub.toString("hex") === r.signer)) ? "log_key_only" : "none");
}

// true: counts, false: does not, null: depends on an open question that no reading has settled.
const settle = (choice, accepting) => (choice === undefined ? null : choice === accepting);
const byWitness = (r) => (r === "contradicts" || r === "not_shown" ? settle(reading.delegation, "final")
  : r === "key_unavailable" ? settle(reading.log_signature, "not_required") : true);
const byRecord = (r) => (r === "covers" ? true : r === "open" ? settle(reading.authorised_when, "seen") : false);

function answer(yes, maybe, limit, basis) {
  const least = (a) => (a.length ? Math.min(...a) : null), na = least(yes);
  let open = least(maybe);
  if (open !== null && na !== null && open >= na) open = null;
  const held = na !== null && na <= limit ? true : open !== null && open <= limit ? "open" : false;
  return { not_after: na, open_not_after: open, held_at_T: held, basis: na === null && open === null ? null : basis };
}

const out = {};
for (const c of meta.cases) {
  const logKeys = c.log_vkeys.map((k) => vkey(art.vkeys[k], 1)), witness = vkey(art.vkeys.witness, 4);
  const pinned = c.local.authorities.map((a) => art.authorities[a]), records = c.records.map((r) => art.records[r]);
  const leaf = H([0], hex(art.entry_hex)), rows = {}, good = [], notes = [];
  for (const id of c.checkpoints) {
    const n = readNote(art.checkpoints[id], logKeys, witness);
    const root = meta.entry_index < n.size ? rootFromPath(meta.entry_index, n.size, leaf, art.inclusion[n.size].map(hex)) : null;
    const inc = !!root && root.equals(n.root), rec = recordStatus(n, records, pinned, logKeys);
    rows[id] = { log_signature: n.log, cosignature: n.cosig, inclusion: inc ? "verified" : "failed", log_key_record: rec };
    if (inc && n.origin === meta.origin && n.cosig === "valid" && n.log !== "invalid") good.push([n.time, rec]);
    notes.push(n);
  }
  const [a, b] = notes, two = rootsFromProof(a.size, b.size, art.consistency_5_8.map(hex), a.root);
  const linked = !!two && two[0].equals(a.root) && two[1].equals(b.root);
  const pick = (f) => good.filter(([, r]) => f(r)).map(([t]) => t), limit = c.T - meta.tolerance;
  const delegated = c.local.delegated_origins.includes(meta.origin);
  out[c.id] = {
    checkpoints: rows, consistency: linked ? "verified" : "failed",
    witness_delegation: answer(pick((r) => delegated && byWitness(r) === true), pick((r) => delegated && byWitness(r) === null),
      limit, "witness delegation + witness clock"),
    key_evidence: answer(pick((r) => byRecord(r) === true), pick((r) => byRecord(r) === null), limit, "log key record + witness clock"),
  };
}
console.log(JSON.stringify(out, null, 1));
