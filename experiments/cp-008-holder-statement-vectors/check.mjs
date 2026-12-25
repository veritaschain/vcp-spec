// Second evaluator for the CP-008 revision 2 draft. Prints [verdict, failed, unassessed] for each case.
import assert from 'node:assert/strict';
import {createHash, createPublicKey, verify as opensslVerify} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {digest, frame, hx, jcs, tree, uint, valid} from '../cp-008-009-review-vectors/vectors.mjs';

const H = 'VCP-CP008-HOLDER-1';
const load = name => JSON.parse(readFileSync(new URL(name, import.meta.url), 'utf8'));
const bytes = text => Buffer.from(text, 'base64');
const equal = (a, b) => jcs(a) === jcs(b);

// --- edwards25519 in projective (X:Y:Z) coordinates, RFC 8032 section 5.1 ---
const P = (1n << 255n) - 19n, ORDER = (1n << 252n) + 27742317777372353535851937790883648493n;
const mod = (a, m = P) => ((a % m) + m) % m;
function pow(a, e) {
  let out = 1n;
  for (a = mod(a); e; e >>= 1n, a = a * a % P) if (e & 1n) out = out * a % P;
  return out;
}
const inverse = a => pow(a, P - 2n);
const D = mod(-121665n * inverse(121666n));
function plus([x1, y1, z1], [x2, y2, z2]) {
  const a = z1 * z2 % P, b = a * a % P, c = x1 * x2 % P, d = y1 * y2 % P, e = D * c % P * d % P;
  const f = mod(b - e), g = mod(b + e);
  return [a * f % P * mod((x1 + y1) * (x2 + y2) - c - d) % P, a * g % P * mod(d + c) % P, f * g % P];
}
function times(k, point) {
  let out = [0n, 1n, 1n];
  for (const bit of k.toString(2)) {
    out = plus(out, out);
    if (bit === '1') out = plus(out, point);
  }
  return out;
}
const little = raw => BigInt('0x' + Buffer.from(raw).reverse().toString('hex'));
const isIdentity = ([x, y, z]) => x === 0n && y === z;
function encode([x, y, z]) {
  const i = inverse(z), n = (y * i % P) | ((x * i % P) & 1n) << 255n;
  return Buffer.from(n.toString(16).padStart(64, '0'), 'hex').reverse();
}
function decode(raw) {
  const n = little(raw), sign = n >> 255n, y = n & ((1n << 255n) - 1n);
  if (y >= P) return null;
  const u = mod(y * y - 1n), w = mod(D * y * y + 1n);
  let x = u * pow(w, 3n) % P * pow(u * pow(w, 7n), (P - 5n) / 8n) % P;
  const check = w * x % P * x % P;
  if (check === mod(-u)) x = x * pow(2n, (P - 1n) / 4n) % P;
  else if (check !== u) return null;
  if (x === 0n && sign) return null;
  return [(x & 1n) === sign ? x : P - x, y, 1n];
}
const BASE = decode(Buffer.from('58' + '66'.repeat(31), 'hex'));

function verify(keyHex, message, text) {
  const raw = Buffer.from(keyHex, 'hex'), key = decode(raw);
  if (!key || isIdentity(key) || !isIdentity(times(ORDER, key))) return null;
  const sig = bytes(text);
  if (sig.length !== 64 || sig.toString('base64') !== text) return false;
  const s = little(sig.subarray(32));
  const k = little(createHash('sha512').update(sig.subarray(0, 32)).update(raw).update(message).digest()) % ORDER;
  const [x, y, z] = times(k, key);
  const ok = s < ORDER && encode(plus(times(s, BASE), [mod(-x), y, z])).equals(sig.subarray(0, 32));
  const spki = Buffer.concat([Buffer.from('302a300506032b6570032100', 'hex'), raw]);
  assert.equal(opensslVerify(null, message, createPublicKey({key: spki, format: 'der', type: 'spki'}), sig), ok);
  return ok;
}

// --- closed schema: only the keywords holder.schema.json uses ---
const {$defs} = load('holder.schema.json');
function fits(rule, x) {
  if (rule.$ref) return fits($defs[rule.$ref.split('/').at(-1)], x);
  if (Object.hasOwn(rule, 'const')) return x === rule.const;
  if (rule.type === 'string') return typeof x === 'string' && x.length >= (rule.minLength ?? 0) &&
    (!rule.pattern || new RegExp(rule.pattern, 'u').test(x));
  if (rule.type === 'array') return Array.isArray(x) && x.length >= rule.minItems && x.every(i => fits(rule.items, i));
  assert.equal(rule.type, 'object');
  return x !== null && typeof x === 'object' && !Array.isArray(x) && rule.required.every(k => Object.hasOwn(x, k)) &&
    Object.keys(x).every(k => Object.hasOwn(rule.properties, k) && fits(rule.properties[k], x[k]));
}

const receiptBytes = r => Buffer.from('LAB/receipt\0' + jcs(r.Fields));
const authentic = r => valid('service', receiptBytes(r), r.Signature);

function interval(entry, U, L) {
  if (!entry || (U !== null && L !== null && L > U)) return null;
  const start = BigInt(entry.Start), revoked = entry.Revocation;
  let end = BigInt(entry.End);
  if (revoked?.EffectiveAtNs !== undefined && BigInt(revoked.EffectiveAtNs) < end) end = BigInt(revoked.EffectiveAtNs);
  if ((U !== null && U < start) || (L !== null && L >= end)) return false;
  if (U === null || U >= end || (revoked && revoked.EffectiveAtNs === undefined)) return null;
  return entry.Governs === 'acceptance' || (L !== null && L >= start) ? true : null;
}

function evaluate(z) {
  const raw = z.SourceRows.map(r => bytes(r.Raw)), digests = raw.map(hx);
  const signed = role => raw.every((b, i) => valid(role.toLowerCase(), b, z.SourceRows[i][role]));
  const facts = {records: equal(digests, z.Selected.Records), historical: signed('Original'),
    approval: signed('Approval'), sourceAuthority: z.SourceAuthority ? true : null};
  const {Envelope: envelope, SourceManifest: list, Trust: trust, Receipt: seen, SourceReceipts: sources} = z;
  if (!envelope) return ['ABSENT', facts];
  const s = envelope.Statement;
  facts.schema = fits($defs.envelope, envelope) && (!list || fits($defs.manifest, list));
  if (Object.values(s).some(x => typeof x === 'number')) return [null, facts];
  const entry = trust?.[s.KeyID];
  facts.signature = z.Keys[s.KeyID] ? verify(z.Keys[s.KeyID], frame(H, 'sign', s), envelope.Signature) : null;
  facts.authority = trust ? entry?.Role === 'holder' && !entry.Excluded : null;
  const {StatementID, ClaimedAtNs, ...rest} = s;
  facts.statement = equal(rest, z.Selected.Statement);
  facts.policy = z.Policy === undefined ? null : hx(bytes(z.Policy)) === s.PolicyDigest;
  facts.retainedRoot = tree(digests)[0] === s.SourceRoot;
  Object.assign(facts, {manifest: null, recordDigests: null, chaining: null});
  let committed = false;
  if (list) {
    const arrays = [...list.Entries.map(e => e.Signatures), list.BatchArtifacts];
    committed = digest(H, 'manifest', list) === s.ManifestDigest;
    facts.manifest = committed && arrays.every(a => new Set(a.map(x => jcs([x.Role, x.ArtifactID]))).size === a.length);
    facts.recordDigests = equal(list.Entries.map(e => e.RecordDigest), digests);
    facts.chaining = !arrays.flat().some(x => ['holder-statement', 'holder-receipt'].includes(x.Role));
  }
  let U = null, L = null;
  for (const r of committed ? sources ?? [] : []) {
    const d = hx(Buffer.concat([receiptBytes(r), bytes(r.Signature)])), at = uint(r.Fields[2]);
    if (authentic(r) && r.Fields[3] && list.BatchArtifacts.some(x => x.Digest === d) && (L === null || at > L)) L = at;
  }
  facts.receipt = seen ? authentic(seen) : null;
  if (seen) {
    const [target, input, at, final] = seen.Fields;
    facts.target = target === s.TargetID;
    facts.input = input === digest(H, 'external', envelope);
    facts.finality = final ? true : null;
    facts.time = at === null ? null : true;
    if (at !== null && facts.receipt && facts.target && facts.input && final) U = uint(at);
    if (U !== null && L !== null && L > U) facts.time = false;
  }
  facts.interval = interval(entry, U, L);
  return [null, facts];
}

function merge(target, patch) {
  if (patch === null || typeof patch !== 'object' || Array.isArray(patch)) return patch;
  const out = target && typeof target === 'object' && !Array.isArray(target) ? {...target} : {};
  for (const [k, x] of Object.entries(patch)) {
    if (x === null) delete out[k];
    else out[k] = merge(out[k], x);
  }
  return out;
}

const {base, cases} = load('vectors.json');
const report = {};
for (const [name, patch] of Object.entries(cases)) {
  const [fixed, facts] = evaluate(merge(base, patch));
  const pick = x => Object.keys(facts).filter(k => facts[k] === x).sort();
  const failed = pick(false), open = pick(null);
  report[name] = [fixed ?? (failed.length ? 'FAIL' : open.length ? 'UNASSESSED' : 'PASS'), failed, open];
}
process.stdout.write(JSON.stringify(report));
