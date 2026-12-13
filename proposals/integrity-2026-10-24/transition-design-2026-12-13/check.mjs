// Standalone reconstruction of the CP-004 toy fixture. Public test material only.
import assert from "node:assert/strict";
import { createHash, createPrivateKey, createPublicKey, sign, verify } from "node:crypto";
import { readFileSync } from "node:fs";

const raw = (s) => Buffer.from(s, "utf8");
const hex = (b) => b.toString("hex");
const hash = (...parts) => createHash("sha256").update(Buffer.concat(parts)).digest();
const sha = (s) => hex(hash(raw(s)));
const canonical = (x) => {
  if (x === null) return "null";
  if (Array.isArray(x)) return "[" + x.map(canonical).join(",") + "]";
  if (typeof x === "object")
    return "{" + Object.keys(x).sort().map(k => canonical(k) + ":" + canonical(x[k])).join(",") + "}";
  assert.equal(typeof x, "string");
  assert(!/[^ -~]/.test(x));
  return JSON.stringify(x);
};
const msg = (label, value) => raw("CP004-LAB-20261213/" + label + "\0" + canonical(value));
const commit = (label, value) => hex(hash(msg(label, value)));
function signature(i, bytes) {
  const key = createPrivateKey({
    format: "der", type: "pkcs8",
    key: Buffer.concat([Buffer.from("302e020100300506032b657004220420", "hex"), Buffer.alloc(32, i)])
  });
  const sig = sign(null, bytes, key);
  assert(verify(null, bytes, createPublicKey(key), sig));
  return sig;
}
const signed = (i, label, body) => ({body, signature: signature(i, msg(label, body)).toString("base64")});

// Iterative pair reduction, carrying a last unpaired node unchanged.
function tree(list) {
  assert(list.length > 0);
  let level = list.map(d => hash(Buffer.of(0), Buffer.from(d, "hex")));
  while (level.length > 1) {
    const next = [];
    for (let i = 0; i < level.length; i += 2)
      next.push(i + 1 === level.length ? level[i] : hash(Buffer.of(1), level[i], level[i + 1]));
    level = next;
  }
  return hex(level[0]);
}
function iso(n) {
  assert(typeof n === "string" && /^(0|[1-9][0-9]{0,18})$/.test(n));
  const value = BigInt(n);
  assert(value <= 9223372036854775807n);
  const seconds = value / 1000000000n;
  const date = new Date(Number(seconds * 1000n)).toISOString().slice(0, 19);
  return date + "." + String(value % 1000000000n).padStart(9, "0") + "Z";
}
const rows = [
  ["a", "1791504000000000000", "10.00"],
  ["b", "1791504000000000001", "10.0"],
  ["c", "1791504000000000256", "0.01"]
];
const sourceList = rows.map(row => {
  const bytes = raw(row.join("|") + "\n");
  return {id: row[0], bytes: hex(hash(bytes)), signatureBytes: hex(hash(signature(1, bytes)))};
});
const source = commit("source-list", sourceList);
const policies = {registration: sha("registration/demo-1\n"), numeric: sha("numeric/unix_no_leap/ns/lexeme-1\n")};
const witness = signed(2, "m-sign", {
  source, root: tree(sourceList.map(s => s.bytes)), count: String(rows.length),
  first: rows[0][0], last: rows.at(-1)[0], policy: policies.registration,
  batch: "old-7", contract: "toy-M", sourceContract: "toy-source", tree: "toy-6962",
  claimedAtNs: "1797120000000000000", key: "witness", target: "service-A"
});
const externalInput = commit("m-external", witness);
const plan = {
  chain: "new-1", map: rows.map(([id]) => [id, "new-" + id]), source, policies,
  rules: sha("one-to-one/keep-order/price-unchanged/ns-to-pair-1\n"),
  sourceContract: "toy-source", targetContract: "toy-X"
};
const planId = commit("plan", plan);
let previous = null;
const events = rows.map(([entry, ns, price], i) => {
  const id = "new-" + entry;
  const event = {id, ns, iso: iso(ns), price, policies, chain: plan.chain, contract: plan.targetContract,
    origin: {entry, plan: planId, kind: "derived"}, mode: i === 0 ? "start" : "linked", previous};
  previous = commit("x-event", event);
  return {event, proof: signed(3, "x-sign", {event: previous, contract: event.contract, id, key: "producer"})};
});
const anchor = signed(5, "x-anchor", {
  contract: "toy-X", tree: "toy-6962", batch: "new-7", chain: plan.chain,
  root: tree(events.map(e => e.proof.body.event)), count: String(rows.length),
  first: events[0].event.id, last: events.at(-1).event.id, policies,
  output: commit("output-list", events), key: "anchor", target: "service-X", claimedAtNs: "1797120001000000000"
});
const attestation = signed(4, "attest", {
  anchorInput: commit("x-external", anchor),
  plan: planId, source, output: commit("output-list", events), count: String(events.length),
  key: "converter", root: tree(events.map(x => x.proof.body.event))
});
const expected = {sourceList, witness, externalInput, plan, events, anchor, attestation};
const file = readFileSync(new URL("./vector.json", import.meta.url), "utf8");
assert.equal(iso("9223372036854775807"), "2262-04-11T23:47:16.854775807Z");
assert.throws(() => iso("9223372036854775808"));
assert.notEqual(events[0].event.iso, events[1].event.iso);
assert.equal(file, JSON.stringify(JSON.parse(canonical(expected)), null, 2) + "\n");
console.log("PASS: Node reconstruction, exact fixture bytes, signatures and ns controls");
