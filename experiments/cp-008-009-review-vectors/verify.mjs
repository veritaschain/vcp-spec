import assert from 'node:assert/strict';
import {X, signature, digest, M, build, bundle, file, jcs, valid, frame, uint, iso, tree, prove} from './vectors.mjs';
import {checkM,checkX,witnessSchema,eventSchema} from './checks.mjs';
import {createHash} from 'node:crypto';

const sha = x => createHash('sha256').update(x).digest('hex');
for (const [n,h] of [
  ['008','5c08e5955d3dcea40ee6b61055a53e1bb22cef843daef48d2a24fb22cdfd02cb'],
  ['009','76b96861e6e7e85c8412bbc8de551bf298f66fc9328f90ce9d067cc0ff9ce55c']
]) assert.equal(sha(file('../../proposals/integrity-split-2026-12-13/VCP-CP-2026-'+n+'.md')),h);

for (const [name,hash] of Object.entries({
  'cases.json':'35b0cae7ed0757fd6c7fe13fb32422042fce6948b12d96d4dac7a726435c525b',
  'cp008.schema.json':'db0dc1f52659d4e91dee5d892c889242a23bc820085268b93c5c689d7a7e1c29',
  'cp009.schema.json':'18cdeab60f7f94383f7fce9833e3b008f776922497ae40dd30f8b8b4741e48e5',
})) assert.equal(sha(file(name)),hash,'input drift '+name);
const data = build();
const pretty = x => Buffer.from(JSON.stringify(x,null,2)+'\n');
const generated = pretty(JSON.parse(jcs(data)));
assert(generated.equals(file('vectors.json')), 'vector drift');
assert(witnessSchema(data.Witness1.Wire) && witnessSchema(data.Witness3.Wire));
assert(eventSchema(data.Migration.Wire) && eventSchema(data.Capture.Wire));
assert.equal(jcs({'\ue000':'e\u0301','𐀀':'é'}),'{"𐀀":"é","":"é"}');
assert.throws(()=>jcs('\ud800'));
assert.throws(()=>tree([]));
assert.throws(()=>bundle(Array(2).fill(data.Capture.Wire.Packages[0])));
const emptyM = structuredClone(data.Witness1.Wire);
emptyM.SourceManifest.Entries = [];
assert(!witnessSchema(emptyM));
assert(!eventSchema({...data.Capture.Wire,Packages:[]}));
assert.equal(iso('0'),'1970-01-01T00:00:00.000000000Z');
assert.equal(iso('9223372036854775807'),'2262-04-11T23:47:16.854775807Z');
for (const n of [2n**53n-1n,2n**53n,2n**53n+1n,1791504000000000000n,1791504000000000001n]) {
  assert.equal(uint(String(n)),n);
  assert.notEqual(iso(String(n)),iso(String(n+1n)));
}
for (const bad of ['', '01', '-0','+1',' 1','1\n','1e5','1.0','１',true,1,'9223372036854775808'])
  assert.throws(()=>uint(bad));
assert.equal(uint('2147483647',1n,2147483647n),2147483647n);
for (const bad of ['0','2147483648']) assert.throws(()=>uint(bad,1n,2147483647n));
const {Wire:w,Paths} = data.Migration;
for (const [count,index] of [['0','0'],['3','3'],['3','-1'],['1','0']])
  assert(!prove(w.Packages[0].EventStatement.EventHash,index,count,Paths[0],w.AnchorEnvelope.AnchorStatement.MerkleRoot));
const {Statement,Signature:s} = data.Witness1.Wire.Envelope;
for (const malformed of [s+'\n',s.slice(0,-2),s+'=',s.slice(0,-4)+'AAAA'])
  assert(!valid('witness',frame(M,'sign',Statement),malformed));

// A test-only local policy authorizes the converter for these two transitions.
function rehearse(m) {
  const wire = m.Wire, plan = wire.DerivationPlan;
  const source = digest(X,'source-list',wire.SourceManifest);
  assert.equal(source,plan.SourceDigest);
  const first = wire.Packages[0].EventCommitment;
  assert.equal(first.ChainMode,'start');
  assert.equal(first.PreviousEventHash,null);
  const records = new Map([['legacy',jcs(m.SourceRows)],['legacy-report','retained\n']]);
  records.set('target',jcs(wire));
  records.set('target-report',m.Report);
  const saved = new Map(records), journal = [];
  let mode = 'shadow';
  function apply(action, signer) {
    if ((action==='cutover' ? 'shadow' : 'halted')!==mode) return false;
    const entry = [action,source,plan.ChainID,m.ExternalInput,String(journal.length)];
    const input = Buffer.from('LAB/transition\0'+jcs(entry));
    const sig = signature(signer,input);
    if (!valid('converter',input,sig)) return false;
    journal.push([entry,sig]);
    mode='live';
    return true;
  }
  assert(apply('cutover','converter'));
  if (checkX(m,'event-signature-changed')[0]==='FAIL') mode='halted';
  assert.equal(mode,'halted');
  assert(!apply('recover','producer'));
  assert.deepEqual(records,saved);
  assert(apply('recover','converter'));
  assert.equal(mode,'live');
  assert.equal(journal.length,2);
  assert.deepEqual(records,saved);
  return sha(jcs(journal));
}

const ops = JSON.parse(file('cases.json'));
assert.deepEqual(Object.keys(ops).sort(),['Migration','Witness3']);
const totals={ABSENT:0,FAIL:0,PASS:0,UNASSESSED:0}, cases={};
for (const suite of Object.keys(ops).sort()) {
  const check=suite==='Witness3'?checkM:checkX;
  for (const op of Object.keys(ops[suite]).sort()) {
    const [verdict,facts]=check(data[suite],op);
    assert.equal(verdict,ops[suite][op],suite+'/'+op);
    const issues = value=>Object.keys(facts).filter(k=>facts[k]===value).sort();
    const failed=issues(false), unknown=issues(null);
    if (op==='failure-and-unknown') assert(failed.length && unknown.length && verdict==='FAIL');
    cases[suite+'/'+op]=[verdict,failed,unknown];
    totals[verdict]++;
  }
}
assert.deepEqual(totals,{ABSENT:1,FAIL:49,PASS:2,UNASSESSED:15});
const positions=data.Trees.reduce((sum,row)=>sum+Number(row[0]),0);
const raw=pretty({cases,positions,sizes:data.Trees.length,totals,transitionLogSHA256:rehearse(data.Migration),vectorSHA256:sha(generated)});
if (process.argv.length===3 && process.argv[2]==='--report') process.stdout.write(raw);
else {
  assert.equal(process.argv.length,2);
  assert(raw.equals(file('results.json')),'result drift');
  console.log('Node OK: review pins, local schema subset, vectors, 71 sizes / 3297 positions, 67 cases');
}
