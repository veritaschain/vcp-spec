// Synthetic review evidence. Public seeds. No real records, deployment keys or network.
import assert from 'node:assert/strict';
import {createHash, createPrivateKey, createPublicKey, sign, verify} from 'node:crypto';
import {readFileSync} from 'node:fs';

export const M = 'VCP-CP008-WITNESS-1', X = 'VCP-CP009-EVENT-1';
export const file = path => readFileSync(new URL(path, import.meta.url));
const utf = text => Buffer.from(text, 'utf8');
const cat = (...parts) => Buffer.concat(parts);
const hex = bytes => bytes.toString('hex');
const sha = bytes => createHash('sha256').update(bytes).digest();
export const hx = bytes => hex(sha(bytes));
const b64 = bytes => bytes.toString('base64');
const genesis = 1791504000000000000n;
const time = offset => String(genesis + BigInt(offset));
const oldProfile = 'lab-archive-1';
const reg = utf('reg/1\n'), num = utf('ns/1 unix_no_leap\n');
const rules = utf('row/1: retain price and label, verify approval, derive UTC\n');
const publicKeys = {}, privateKeys = {};
for (const role of ['original','approval','witness','producer','anchor','converter','service']) {
  const seed = sha(utf('PUBLIC cp008-009 test/' + role));
  const key = createPrivateKey({
    type: 'pkcs8', format: 'der', key: cat(Buffer.from('302e020100300506032b657004220420', 'hex'), seed)
  });
  privateKeys[role] = key;
  publicKeys[role] = createPublicKey(key);
}
export function valid(role, raw, encoded) {
  if (typeof encoded !== 'string' || !Object.hasOwn(publicKeys, role)) return false;
  const signature = Buffer.from(encoded, 'base64');
  return signature.length === 64 && b64(signature) === encoded &&
    verify(null, raw, publicKeys[role], signature);
}
export function signature(role, bytes) {
  const encoded = b64(sign(null, bytes, privateKeys[role]));
  assert(valid(role, bytes, encoded));
  return encoded;
}

// JS sort compares unsigned UTF-16 code units. No numeric tokens in this subset.
export function jcs(x) {
  if (x === null || typeof x === 'boolean') return JSON.stringify(x);
  if (typeof x === 'string') {
    assert(x.isWellFormed());
    return JSON.stringify(x);
  }
  if (Array.isArray(x)) return '[' + x.map(jcs).join(',') + ']';
  assert.equal(typeof x, 'object');
  return '{' + Object.keys(x).sort().map(k => jcs(k) + ':' + jcs(x[k])).join(',') + '}';
}
export const frame = (p, k, x) => cat(utf(p + '/' + k), Buffer.of(0), utf(jcs(x)));
export const digest = (p, k, x) => hx(frame(p, k, x));
export function uint(s, lo = 0n, hi = 9223372036854775807n) {
  assert(typeof s === 'string' && /^(0|[1-9][0-9]{0,18})$/.test(s));
  const n = BigInt(s);
  assert(n >= lo && n <= hi);
  return n;
}
export function iso(ns) {
  const n = uint(ns);
  const whole = new Date(Number(n / 1000000000n * 1000n)).toISOString().slice(0, 19);
  return whole + '.' + String(n % 1000000000n).padStart(9,'0') + 'Z';
}

const leaf = h => sha(cat(Buffer.of(0), Buffer.from(h, 'hex')));
const inner = (l,r) => sha(cat(Buffer.of(1), l, r));
export function tree(list) {
  assert(list.length);
  const levels = [list.map(leaf)];
  while (levels.at(-1).length > 1) {
    const next = [], row = levels.at(-1);
    for (let i = 0; i < row.length; i += 2)
      next.push(i + 1 === row.length ? row[i] : inner(row[i], row[i+1]));
    levels.push(next);
  }
  const paths = list.map((_, index) => {
    const path = [];
    for (const row of levels.slice(0,-1)) {
      const sibling = index ^ 1;
      if (sibling < row.length) path.push(hex(row[sibling]));
      index = Math.floor(index / 2);
    }
    return path;
  });
  return [hex(levels.at(-1)[0]), paths];
}

// Determine sibling positions from width and index. Consume every node exactly once.
export function prove(eventHash, index, count, path, root) {
  if (!Array.isArray(path) || ![eventHash,root,...path].every(x =>
    typeof x === 'string' && /^[a-f0-9]{64}$/.test(x))) return false;
  let n, p;
  try {
    n = Number(uint(count,1n,2147483647n));
    p = Number(uint(index,0n,BigInt(n-1)));
  } catch { return false; }
  let acc = leaf(eventHash), used = 0;
  while (n > 1) {
    if (p % 2 || p + 1 < n) {
      if (used === path.length) return false;
      const h = Buffer.from(path[used++], 'hex');
      acc = p % 2 ? inner(h,acc) : inner(acc,h);
    }
    n = Math.ceil(n/2);
    p = Math.floor(p/2);
  }
  return used === path.length && hex(acc) === root;
}

function archive(n) {
  const SourceRows = [], Entries = [], list = [];
  const artifact = (Role, ArtifactID, bytes) => ({ArtifactID, Role, Digest:hx(bytes)});
  const labels = ['東京', 'e\u0301', 'é'], prices = ['10.00','10.0','0.01'];
  for (let i = 0; i < n; ++i) {
    const id = 'old-' + i;
    const raw = utf([id,time(i),prices[i],labels[i]].join('|') + '\n');
    const Original = signature('original',raw), Approval = signature('approval',raw);
    SourceRows.push({Raw:b64(raw), Original, Approval});
    const Signatures = [
      artifact('original',id+'-original',Buffer.from(Original,'base64')),
      artifact('approval',id+'-approval',Buffer.from(Approval,'base64'))
    ];
    Entries.push({EventID:id,RecordDigest:hx(raw),Signatures});
    list.push({EntryID:id, Artifacts:[artifact('record',id,raw),...Signatures]});
  }
  const [root] = tree(Entries.map(e => e.RecordDigest));
  const BatchArtifacts = [artifact('anchor','root',Buffer.from(root,'hex')), artifact('policy','reg',reg)];
  list.push({EntryID:'@batch', Artifacts:BatchArtifacts});
  return {SourceRows, manifest:{Entries,BatchArtifacts}, list, root};
}

function witness(n) {
  const {SourceRows,manifest,root} = archive(n);
  const Statement = {
    Profile:M, StatementID:'w-'+n, WitnessID:'custodian', KeyID:'witness',
    SourceProfile:oldProfile, ProducerID:'issuer', StreamID:'original-stream', BatchID:'archive-'+n,
    TreeScheme:'lab-6962', SourceRoot:root, ManifestDigest:digest(M,'manifest',manifest),
    EventCount:String(n), FirstEventID:manifest.Entries[0].EventID, LastEventID:manifest.Entries.at(-1).EventID,
    PolicyID:'reg', PolicyDigest:hx(reg), ClaimedAtNs:time(100), TargetID:'lab-service'
  };
  const Envelope = {Statement,Signature:signature('witness',frame(M,'sign',Statement))};
  return {SourceRows,Wire:{SourceManifest:manifest,Envelope},ExternalInput:digest(M,'external',Envelope)};
}
const ctx = {
  ContractID:X, SchemaDigest:hx(file('cp009.schema.json')),
  RegistrationPolicyBinding:{PolicyID:'reg',PolicyVersion:'1',PolicyDigest:hx(reg)},
  NumericPolicyBinding:{PolicyID:'ns',PolicyVersion:'1',PolicyDigest:hx(num)}
};
function pack(i, source = null, plan = null, prev = null) {
  let Label = 'standalone', Price = '42.50', TimestampInt = time(i), Origin = {Kind:'capture'};
  if (source) {
    const raw = Buffer.from(source.Raw, 'base64');
    for (const [role,sig] of [['original',source.Original],['approval',source.Approval]]) assert(valid(role,raw,sig));
    const [old,t,p,l] = raw.toString().slice(0,-1).split('|');
    Label = l;
    Price = p;
    TimestampInt = t;
    Origin = {Kind:'derived',SourceEntryID:old,PlanDigest:plan};
  }
  const ids = {ActorID:'producer',EventID:(source?'new-':'cap-')+i,ChainID:source?'target':'capture'};
  const EventCommitment = {
    ...ctx, Header:{...ids, EventType:'LAB', PolicyID:'reg', TimestampISO:iso(TimestampInt),TimestampInt},
    Payload:{Price,Label,Approval:source?.Approval ?? null}, PolicyIdentification:source?{PolicyID:'reg'}:null,
    Origin, ChainMode:source?(prev?'linked':'start'):'none', PreviousEventHash:prev
  };
  const EventStatement = {...ids, ContractID:X, EventHash:digest(X,'event',EventCommitment),KeyID:'producer'};
  return {EventCommitment,EventStatement,Signature:signature('producer',frame(X,'event-sign',EventStatement))};
}
export function bundle(Packages) {
  const ids = Packages.map(p => p.EventStatement.EventID);
  assert.equal(new Set(ids).size,ids.length);
  const [MerkleRoot,Paths] = tree(Packages.map(p => p.EventStatement.EventHash));
  const ChainID = Packages[0].EventStatement.ChainID;
  const AnchorStatement = {
    ContractID:X, BatchID:ChainID+'-'+ids.length,ActorID:'producer',ChainID,KeyID:'anchor',
    MerkleRoot,EventCount:String(ids.length),FirstEventID:ids[0],LastEventID:ids.at(-1),
    OutputDigest:digest(X,'output-list',Packages),RegistrationPolicyBinding:ctx.RegistrationPolicyBinding,
    NumericPolicyBinding:ctx.NumericPolicyBinding,RecordedAtNs:time(1000),TargetID:'lab-service'
  };
  const AnchorEnvelope = {AnchorStatement,Signature:signature('anchor',frame(X,'anchor-sign',AnchorStatement))};
  return {Wire:{Packages,AnchorEnvelope},Paths,ExternalInput:digest(X,'external',AnchorEnvelope)};
}
function migrate() {
  const {SourceRows,list} = archive(3);
  const Mapping = list.slice(0,-1).map((r,i) => ({SourceEntryID:r.EntryID,EventID:'new-'+i}));
  const DerivationPlan = {...ctx, SourceDigest:digest(X,'source-list',list),SourceContractID:oldProfile,
    RuleDigest:hx(rules),ChainID:'target',Mapping};
  const PlanDigest = digest(X,'plan',DerivationPlan), out = [];
  let Report = '';
  for (const [i,row] of SourceRows.entries()) {
    const item = pack(i,row,PlanDigest,out.at(-1)?.EventStatement.EventHash ?? null);
    out.push(item);
    const {Header,Payload} = item.EventCommitment;
    Report += [Buffer.from(row.Raw,'base64').toString().slice(0,-1),Header.EventID,Header.TimestampInt,
      Payload.Price,Payload.Label,'ns-to-ns','price-as-text','exact','lab-only'].join('|')+'\n';
  }
  const b = bundle(out);
  const MigrationStatement = {ContractID:X,SourceDigest:DerivationPlan.SourceDigest,PlanDigest,
    OutputDigest:b.Wire.AnchorEnvelope.AnchorStatement.OutputDigest,AnchorInputDigest:b.ExternalInput,
    ConverterID:'migration-lab',KeyID:'converter',ClaimedAtNs:time(2000), ReportDigest:hx(utf(Report))};
  const Attestation = {MigrationStatement,Signature:signature('converter',frame(X,'migration-sign',MigrationStatement))};
  Object.assign(b.Wire,{SourceManifest:list,DerivationPlan,Attestation});
  return {...b,Report,SourceRows};
}

export function build() {
  const Trees = [], events = Array.from({length:257},(_,i) => pack(i));
  const sizes = [...Array.from({length:65},(_,i) => i+1),127,128,129,255,256,257];
  for (const n of sizes) {
    const b = bundle(events.slice(0,n));
    const {AnchorStatement:a,Signature} = b.Wire.AnchorEnvelope;
    assert(valid('anchor',frame(X,'anchor-sign',a),Signature));
    b.Paths.forEach((path,i) => assert(prove(events[i].EventStatement.EventHash,String(i),a.EventCount,path,a.MerkleRoot)));
    Trees.push([String(n),a.MerkleRoot,hx(utf(jcs(b.Paths))),b.ExternalInput]);
  }
  const Keys = Object.fromEntries(Object.entries(publicKeys).map(([role,k]) =>
    [role, b64(k.export({format:'der',type:'spki'}).subarray(-32))]));
  return {Keys, Witness1:witness(1), Witness3:witness(3), Capture:bundle([events[0]]), Migration:migrate(),Trees};
}
