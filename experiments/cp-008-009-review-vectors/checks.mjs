// Known-answer tests. Only the fixed test profile and its pinned evidence are supported.
import assert from 'node:assert/strict';
import {M, X, file, frame, hx, digest, iso, signature, valid, prove, uint, jcs, tree} from './vectors.mjs';

const same = (a,b) => jcs(a) === jcs(b);
export const status = facts => Object.values(facts).includes(false) ? 'FAIL' :
  Object.values(facts).includes(null) ? 'UNASSESSED' : 'PASS';

// Only keywords used by these two local schemas. No external schema loading.
function compile(name) {
  const root = JSON.parse(file(name));
  function matches(s,v) {
    if (s.$ref) return matches(root.$defs[s.$ref.split('/').at(-1)], v);
    if (s.oneOf && s.oneOf.filter(r => matches(r,v)).length !== 1) return false;
    if (s.anyOf && !s.anyOf.some(r => matches(r,v))) return false;
    if (s.allOf && !s.allOf.every(r => matches(r,v))) return false;
    if (s.if && !matches(matches(s.if,v) ? s.then : s.else,v)) return false;
    if (Object.hasOwn(s,'const') && v !== s.const) return false;
    if (s.enum && !s.enum.includes(v)) return false;
    if (s.type === 'null') return v === null;
    if (s.type === 'string') return typeof v === 'string' && v.isWellFormed() &&
      (!s.minLength || v.length >= s.minLength) && (!s.pattern || new RegExp(s.pattern,'u').test(v));
    if (s.type === 'array') return Array.isArray(v) && v.length >= s.minItems && v.every(x=>matches(s.items,x));
    if (s.properties) {
      if (!v || Array.isArray(v) || typeof v !== 'object') return false;
      if (s.required && s.required.some(k=>!Object.hasOwn(v,k))) return false;
      for (const key of Object.keys(v)) {
        if (Object.hasOwn(s.properties,key)) {
          if (!matches(s.properties[key],v[key])) return false;
        } else if (s.additionalProperties === false) return false;
      }
    }
    return true;
  }
  return v => matches(root,v);
}
export const witnessSchema = compile('cp008.schema.json');
export const eventSchema = compile('cp009.schema.json');

function receipt(op, target, external) {
  if (['receipt-missing','failure-and-unknown'].includes(op)) return {receipt:null};
  const t = op==='time-missing' ? null : '1791504000000003000';
  const record = [op==='receipt-other-target' ? 'other' : 'lab-service',
    op==='receipt-other-input' ? '0'.repeat(64) : external,t,op!=='receipt-not-final'];
  const bytes = Buffer.from('LAB/receipt\0' + jcs(record));
  const signed = signature('service',bytes);
  return {receipt:valid('service',bytes,signed),target:record[0]===target,input:record[1]===external,
    time:t===null ? null : uint(t)>1791504000000000000n, finality:record[3] ? true : null};
}

function source(rows, original, op) {
  const check = (role,prop) => rows.every(row=>valid(role,Buffer.from(row.Raw,'base64'),row[prop]));
  return {records:same(rows.map(r=>r.Raw),original.map(r=>r.Raw)), historical:check('original','Original'),
    approval:op==='missing-approval' ? null : check('approval','Approval'),
    sourceAuthority:op==='historical-authorization-missing' ? null : true};
}

export function checkM(ref,op) {
  const {Wire:w,SourceRows:rows} = structuredClone(ref);
  const {Envelope:e,SourceManifest:list} = w, s = e.Statement;
  if (op==='source-approval-changed') rows[0].Approval=rows[1].Approval;
  if (op==='different-source') rows[0].Raw=rows[1].Raw;
  const facts=source(rows,ref.SourceRows,op);
  if (op==='absent') {
    delete w.Envelope;
    assert(!w.Envelope && status(facts)==='PASS');
    return ['ABSENT',facts];
  }
  if (['bad-signature','failure-and-unknown'].includes(op)) e.Signature=rows[0].Original;
  if (op==='order-changed') list.Entries.reverse();
  if (op==='duplicate-artifact') list.BatchArtifacts.push(list.BatchArtifacts[0]);
  if (op==='extra-member') s.Unlisted='field';
  if (op==='count-as-number') {
    s.EventCount=3;
    facts.schema=witnessSchema(w);
    return [status(facts),facts];
  }
  const changes={
    'resigned-count':{EventCount:'2'}, 'resigned-first':{FirstEventID:'old-1'},
    'resigned-last':{LastEventID:'old-1'}, 'resigned-source-root':{SourceRoot:'0'.repeat(64)},
    'resigned-policy':{PolicyDigest:'0'.repeat(64)}, 'resigned-key-id':{KeyID:'producer'}
  };
  if (changes[op]) {
    Object.assign(s,changes[op]);
    e.Signature=signature('witness',frame(M,'sign',s));
  }
  const observed=1791504000000003000n, expiry=observed+(op==='outside-interval' ? -1n : 1n);
  facts.authority=op==='trust-missing' ? null :
    s.KeyID==='witness' && observed>=1791504000000000000n && observed<=expiry && op!=='revoked-key';
  facts.signature=valid('witness',frame(M,'sign',s),e.Signature);
  if (changes[op]) assert(facts.signature);
  facts.schema=witnessSchema(w);
  facts.manifest=op==='manifest-missing' ? null :
    same(list,ref.Wire.SourceManifest) && digest(M,'manifest',list)===s.ManifestDigest;
  facts.policy=op==='source-policy-missing' ? null : s.PolicyDigest===hx(Buffer.from('reg/1\n'));
  facts.statement=same(s,ref.Wire.Envelope.Statement);
  const rawDigests=rows.map(row=>hx(Buffer.from(row.Raw,'base64')));
  facts.recordDigests=op==='manifest-missing' ? null :
    same(list.Entries.map(x=>x.RecordDigest),rawDigests);
  facts.retainedRoot=tree(rawDigests)[0]===s.SourceRoot;
  Object.assign(facts,receipt(op,s.TargetID,digest(M,'external',e)));
  if (op==='bad-signature') assert(facts.historical && !facts.signature);
  return [status(facts),facts];
}

export function checkX(ref,op) {
  const z=structuredClone(ref), w=z.Wire, paths=z.Paths;
  const {Packages:items,AnchorEnvelope:env,Attestation:att,DerivationPlan:plan,SourceManifest:list}=w;
  const a=env.AnchorStatement, t=att.MigrationStatement;
  const p=items[0], e=p.EventCommitment, s=p.EventStatement;
  if (op==='unsupported-profile') return ['UNASSESSED',{selector:null}];
  if (op==='subset') {
    const validAnchor=valid('anchor',frame(X,'anchor-sign',a),env.Signature);
    const member=prove(s.EventHash,'0',a.EventCount,paths[0],a.MerkleRoot);
    assert(validAnchor && member);
    return ['UNASSESSED',{membership:member,fullBatch:null}];
  }
  switch(op) {
    case 'duplicate-event': items[1]=p; break;
    case 'order-changed': items.reverse(); break;
    case 'wrong-chain': e.Header.ChainID='old'; break;
    case 'missing-predecessor': items[1].EventCommitment.PreviousEventHash=null; break;
    case 'old-as-predecessor': e.PreviousEventHash=list[0].Artifacts[0].Digest; break;
    case 'wrong-origin': e.Origin.Kind='capture'; break;
    case 'approval-changed': e.Payload.Approval=items[1].EventCommitment.Payload.Approval; break;
    case 'extra-package-member': p.Extra='x'; break;
    case 'resigned-bad-iso':
    case 'resigned-wrong-policy':
      if (op==='resigned-bad-iso') e.Header.TimestampISO=iso('1791504000000000001');
      else e.Header.PolicyID='wrong';
      s.EventHash=digest(X,'event',e);
      p.Signature=signature('producer',frame(X,'event-sign',s)); break;
    case 'event-signature-changed': p.Signature=items[1].Signature; break;
    case 'anchor-signature-changed':
    case 'failure-and-unknown': env.Signature=p.Signature; break;
    case 'converter-signature-changed': att.Signature=p.Signature; break;
    case 'short-path': paths[0].pop(); break;
    case 'extra-path': paths[0].push('0'.repeat(64)); break;
    case 'bad-node-length': paths[0][0]='00'; break;
    case 'misplaced-batch': list.reverse(); break;
    case 'duplicate-entry': list[1].EntryID=list[0].EntryID; break;
    case 'duplicate-artifact': list[0].Artifacts.push(list[0].Artifacts[0]); break;
    case 'batch-in-mapping': plan.Mapping[0].SourceEntryID='@batch'; break;
    case 'duplicate-target': plan.Mapping[1].EventID='new-0'; break;
    case 'missing-mapping': plan.Mapping.pop(); break;
    case 'changed-report': z.Report+=' '; break;
  }
  const changes={'resigned-count':{EventCount:'2'},'resigned-first':{FirstEventID:'new-1'},
    'resigned-last':{LastEventID:'new-1'},'resigned-wrong-output':{OutputDigest:'0'.repeat(64)}};
  if (changes[op]) {
    Object.assign(a,changes[op]);
    env.Signature=signature('anchor',frame(X,'anchor-sign',a));
  }
  const facts=source(z.SourceRows,ref.SourceRows,op);
  facts.schema=eventSchema(w);
  facts.archive=op==='source-list-missing' ? null : same(list,ref.Wire.SourceManifest) &&
    digest(X,'source-list',list)===plan.SourceDigest && t.SourceDigest===plan.SourceDigest;
  facts.plan=same(plan,ref.Wire.DerivationPlan) && digest(X,'plan',plan)===t.PlanDigest;
  facts.authority=op==='missing-converter-authority' ? null : t.KeyID==='converter';
  const entries=list.map(x=>x.EntryID), targets=items.map(x=>x.EventCommitment.Header.EventID);
  const distinct=a=>new Set(a).size===a.length;
  facts.archiveStructure=op==='source-list-missing' ? null :
    entries.at(-1)==='@batch' && distinct(entries) &&
    list.every(x=>distinct(x.Artifacts.map(y=>y.ArtifactID)));
  facts.mapping=op==='source-list-missing' ? null :
    plan.Mapping.length===targets.length && entries.length===targets.length+1 &&
    distinct(targets) && plan.Mapping.every((m,i)=>m.SourceEntryID===entries[i] &&
      m.EventID===targets[i] && !entries.includes(m.EventID));
  const ids=[], hashes=[];
  for (const [i,item] of items.entries()) {
    const body=item.EventCommitment, h=body.Header, st=item.EventStatement;
    ids.push(h.EventID);
    facts['event'+i]=same(item,ref.Wire.Packages[i]);
    facts['identity'+i]=st.KeyID==='producer' && [body,st,a].every(x=>x.ContractID===X) &&
      st.ActorID===h.ActorID && h.ActorID===a.ActorID && st.EventID===h.EventID &&
      [st,h,a].every(x=>x.ChainID===plan.ChainID);
    facts['origin'+i]=same(body.Origin,{Kind:'derived',PlanDigest:t.PlanDigest,
      SourceEntryID:ref.Wire.SourceManifest[i].EntryID});
    facts['innerApproval'+i]=op==='missing-approval' ? null :
      valid('approval',Buffer.from(z.SourceRows[i].Raw,'base64'),body.Payload.Approval);
    facts['time'+i]=iso(h.TimestampInt)===h.TimestampISO;
    facts['policy'+i]=h.PolicyID===body.RegistrationPolicyBinding.PolicyID &&
      h.PolicyID===body.PolicyIdentification.PolicyID &&
      ['NumericPolicyBinding','RegistrationPolicyBinding'].every(k=>
        [a,plan,ref.Wire.DerivationPlan].every(x=>same(x[k],body[k])));
    facts['chain'+i]=body.ChainMode===(i===0?'start':'linked') &&
      body.PreviousEventHash===(hashes.at(-1) ?? null);
    hashes.push(digest(X,'event',body));
    facts['signature'+i]=st.EventHash===hashes[i] && valid('producer',frame(X,'event-sign',st),item.Signature);
    const idx=i===0 && op==='wrong-inclusion-index' ? '1' : String(i);
    facts['proof'+i]=prove(hashes[i],idx,a.EventCount,paths[i],a.MerkleRoot);
  }
  facts.tree=tree(hashes)[0]===a.MerkleRoot;
  facts.list=digest(X,'output-list',items)===a.OutputDigest && a.OutputDigest===t.OutputDigest;
  facts.batch=new Set(ids).size===ids.length && BigInt(ids.length)===uint(a.EventCount,1n,2147483647n)
    && a.FirstEventID===ids[0] && a.LastEventID===ids.at(-1);
  facts.anchor=valid('anchor',frame(X,'anchor-sign',a),env.Signature);
  const ext=digest(X,'external',env);
  facts.attestation=valid('converter',frame(X,'migration-sign',t),att.Signature);
  facts.link=ext===t.AnchorInputDigest && hx(Buffer.from(z.Report))===t.ReportDigest;
  Object.assign(facts,receipt(op,a.TargetID,ext));
  if (changes[op]) assert(facts.anchor);
  if (op==='event-signature-changed') assert(facts.tree && !facts.list && !facts.signature0);
  if (op==='resigned-wrong-policy' || op==='resigned-bad-iso')
    assert(facts.signature0 && !(facts.time0 && facts.policy0));
  return [status(facts),facts];
}
