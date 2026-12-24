// Offline check of these bounded fixtures ONLY. No production inputs.
// Use Node.js 24. No installation, network calls or writes are needed.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash, createPublicKey, verify } from 'node:crypto';
const read = f => readFileSync(new URL(f, import.meta.url));
const json = f => JSON.parse(read(f));
const H = (...parts) => parts.reduce((h, p) => h.update(p), createHash('sha256')).digest();
const hex = b => b.toString('hex');
const unhex = s => Buffer.from(s, 'hex');
const fixed = (b, n) => assert(Buffer.isBuffer(b) && b.length === n);
const shape = (obj, ...keys) => {
  assert(obj instanceof Map && obj.size === keys.length && keys.every(k => obj.has(k)));
};
const utf8 = new TextDecoder('utf-8', {fatal:true, ignoreBOM:true});
// Read only the definite CBOR subset used by these small test inputs.
function decode(b) {
  assert(Buffer.isBuffer(b) && b.length <= 4096);
  let off = 0;
  function bytes(n) {
    assert(off+n <= b.length);
    const at = off;
    off += n;
    return b.subarray(at, off);
  }
  function next(depth) {
    assert(depth < 12);
    const first = bytes(1)[0], ai = first & 31, major = first >> 5;
    if (first === 244 || first === 245) return first === 245;
    if (first === 246) return null;
    assert(ai <= 25);
    const n = ai < 24 ? ai : ai === 24 ? bytes(1)[0] : bytes(2).readUInt16BE();
    if (major === 0) return n;
    if (major === 1) return -1-n;
    if (major === 2) return bytes(n);
    if (major === 3) return utf8.decode(bytes(n));
    if (major === 4 && n <= 32) return Array.from({length:n}, () => next(depth+1));
    if (major === 5 && n <= 32) {
      const m = new Map();
      for (let i=0; i<n; i++) {
        const k = next(depth+1);
        assert(Number.isInteger(k) && !m.has(k));
        m.set(k,next(depth+1));
      }
      return m;
    }
    if (major === 6 && n === 18 && depth === 0) return {sign1:next(1)};
    throw Error('Outside the fixture subset');
  }
  const v = next(0);
  assert.equal(off,b.length);
  return v;
}
function envelope(raw) {
  const {sign1} = decode(raw);
  assert(Array.isArray(sign1) && sign1.length === 4);
  const [ph,u,p,sig] = sign1;
  const hdr = decode(ph);
  assert(u instanceof Map && hdr instanceof Map);
  fixed(sig,64);
  return {ph,hdr,u,p,sig};
}
function valid(pk, msg, sig) {
  const k = unhex(pk);
  fixed(k,32);
  const key = createPublicKey({key:{kty:'OKP',crv:'Ed25519',x:k.toString('base64url')},format:'jwk'});
  return verify(null,msg,key,sig);
}
function checkSignature(obj, pk, content) {
  // Sig_structure with empty external_aad. Both bstrs are 24..255 bytes in this set.
  const bstr = b => {
    assert(Buffer.isBuffer(b) && b.length>=24 && b.length<=255);
    return Buffer.concat([Buffer.from([88,b.length]),b]);
  };
  const msg=Buffer.concat([unhex('846a'),Buffer.from('Signature1'),bstr(obj.ph),unhex('40'),bstr(content)]);
  assert(valid(pk,msg,obj.sig), 'fixture signature did not verify');
}
function inputDigest(file, local) {
  const raw = read('data/'+file+'.cbor'), obj=envelope(raw);
  assert.equal(hex(raw.subarray(0,2)),'d284');
  shape(obj.u);
  assert.equal(obj.hdr.get(1),-8); // unmodified historical issuer fixture
  assert.equal(obj.hdr.get(15).get(1),'https://issuer.example');
  if (file === 'candidate') assert.equal(obj.hdr.get(15).get(2),local.subject);
  checkSignature(obj,local.issuer_public,obj.p);
  // Already in registered form. Use original bytes as received, no re-encoding.
  return H(raw);
}
function proof(b, consistency) {
  const m=decode(b);
  shape(m,1,2);
  const leaf=m.get(1), path=m.get(2);
  assert(Array.isArray(path));
  if (consistency) {
    fixed(leaf,32);
    assert(path.length>0 && Array.isArray(path[0]) && path[0][0]===false);
  } else {
    assert(Array.isArray(leaf) && leaf.length===3);
    fixed(leaf[0],32); fixed(leaf[2],32);
    assert(typeof leaf[1] === 'string' && Buffer.byteLength(leaf[1])>=1 && Buffer.byteLength(leaf[1])<=1024);
  }
  for (const pair of path) {
    assert(Array.isArray(pair) && pair.length===2 && typeof pair[0]==='boolean');
    fixed(pair[1],32);
  }
  return {leaf,path,consistency};
}
function fold({leaf,path,consistency}) {
  let newer=consistency ? leaf : H(leaf[0],H(Buffer.from(leaf[1])),leaf[2]);
  let old=consistency ? leaf : null;
  for (const [left,sibling] of path) {
    if (left && old) old=H(sibling,old);
    newer=left ? H(sibling,newer) : H(newer,sibling);
  }
  return {newer,old,digest:consistency ? null : leaf[2]};
}
function inspect(name, auth, local) {
  const raw=read('data/'+name+'.cbor'), obj=envelope(raw);
  const {u,hdr,p}=obj;
  assert.equal(p,null);
  assert.equal(hdr.get(395),local.vds);
  assert.equal(hdr.get(1),local.algorithm);
  assert.equal(hdr.get(15).get(1),local.service);
  assert.equal(hdr.get(15).get(2),local.subject);
  assert(hdr.get(4).equals(Buffer.from(auth.doc.kid)));
  shape(u,396);
  const vdp=u.get(396), parsed=[];
  assert(vdp instanceof Map && vdp.size>0);
  for (const [label,items] of vdp) {
    assert((label===-1 || label===-2) && Array.isArray(items) && items.length>0);
    for (const b of items) parsed.push(proof(b,label===-2));
  }
  const parts=parsed.map(fold);
  const root=parts[0].newer;
  assert(parts.every(x => x.newer.equals(root)), 'receipt-wide root mismatch');
  // Diagnostic cryptographic check with the available key, even in T1/T2.
  // External evidence checks below decide which claims this can support.
  checkSignature(obj,auth.doc.public,root);
  const hash=hex(H(raw));
  const applies=auth.doc.receipt_sha256===null || auth.doc.receipt_sha256===hash;
  return {name,hash,root:hex(root),sig:hex(obj.sig),ph:hex(obj.ph),applies,
    older:parts.filter(x=>x.old).map(x=>hex(x.old)),digests:parts.filter(x=>x.digest).map(x=>hex(x.digest))};
}
function assessment(s) {
  const local=json('data/local.json'), supplied=json('data/presented.json');
  if (s.prior !== 'pinned') delete local.latest_preverified_root;
  if (s.trust === 'presenter_only') delete local.authority;
  const grant=s.trust==='receipt_specific' ? supplied.receipt_specific : supplied.service;
  assert(valid(grant.signer,unhex(grant.body),unhex(grant.signature)));
  const trusted=grant.signer===local.authority;
  const doc=JSON.parse(unhex(grant.body));
  assert(doc.service===local.service && doc.algorithm===local.algorithm && doc.vds===local.vds);
  const input=s.statement ? hex(inputDigest('candidate',local)) : null;
  const old=local.latest_preverified_root ?? null;
  const main=inspect(s.receipt,{doc},local);
  const aux=s.bridge ? inspect(s.bridge,{doc},local) : null;
  const combined=main.older.length>0;
  assert(main.digests.length>0 && !(combined && aux));
  if (aux) assert(aux.older.length>0 && aux.digests.length===0);
  const bridge=combined ? main : aux;
  const key=s.trust==='deny' ? 'denied' : !trusted || !main.applies ? 'insufficient'
           : aux && !aux.applies ? 'partial' : 'pass';
  const digest=!input ? 'missing_statement' : main.digests.every(x=>x===input) ? 'pass' : 'mismatch';
  const link=!bridge ? 'no_proof' : !old ? 'missing_trusted_root'
           : !bridge.older.includes(old) ? 'no_match' : bridge.root!==main.root ? 'different_target' : 'pass';
  // Proposed local disposition only. "open" leaves a question to the WG.
  // Do not accept a subset of a failed mixed receipt.
  let inclusion='pass',continuity='pass',reason='linked';
  if (key==='denied') {
    inclusion=continuity='denied'; reason='successor_disallowed';
  } else if (key==='insufficient') {
    inclusion=continuity='insufficient'; reason='no_independent_configuration_authority';
  } else if (digest==='mismatch') {
    inclusion='failed'; continuity='withheld'; reason='second_statement_digest_differs';
  } else if (link==='no_match') {
    if (combined) inclusion='withheld';
    continuity='failed'; reason='no_proof_for_selected_old_root';
  } else if (link==='different_target') {
    continuity='failed'; reason='newer_root_not_target';
  } else if (key==='partial') {
    continuity='insufficient'; reason='bridge_not_authorized_by_exact_receipt_record';
  } else if (link==='no_proof') {
    continuity='insufficient'; reason='no_consistency_receipt';
  } else if (link==='missing_trusted_root') {
    assert(combined && !old);
    inclusion='open'; continuity='insufficient'; reason='mixed_without_trusted_root';
  } else if (digest==='missing_statement') {
    assert(combined);
    inclusion='insufficient'; continuity='open'; reason='mixed_without_statement';
  }
  const checkpoint=continuity==='pass' && inclusion==='pass' ? 'update':'hold';
  const report={signature_math:'pass',key,digest,link,inclusion,continuity,checkpoint,reason};
  return {id:s.id,report,evidence:{statement_sha256:input,authorized_previous:old,
    next_local:checkpoint==='update'?main.root:old,receipt_sha256:main.hash,root:main.root,
    candidate_digests:main.digests,old_roots:bridge?.older??[],bridge_root:bridge?.root??null,
    separate_bridge_sha256:aux?.hash??null,
    matching_header_and_signature:aux ? aux.sig===main.sig && aux.ph===main.ph : null,
    grant_scope:doc.receipt_sha256,authority_pinned:trusted}};
}
const cases=json('cases.json');
const results=cases.map(assessment);
// Reference data is consulted for assertions only, after all assessments.
const want=json('expected.json'), tree=json('data/tree.json');
assert.deepEqual(results.map(r=>r.id),Object.keys(want));
for (const r of results) {
  assert.deepEqual(r.report,want[r.id],r.id);
  assert.equal(r.evidence.root,tree.R4);
}
const e=id=>results.find(x=>x.id===id).evidence;
assert.equal(new Set(['M1','M2','M3','T1','T2'].map(id=>e(id).receipt_sha256)).size,1);
assert.equal(new Set(['S1','S2','S3','S4','T3'].map(id=>e(id).receipt_sha256)).size,1);
assert.deepEqual(e('M1').old_roots,[tree.R1,tree.R3]);
assert.equal(json('data/presented.json').old_root_claim,tree.R3);
assert.equal(e('M2').authorized_previous,null);
assert.equal(e('M3').statement_sha256,null);
assert.deepEqual(e('M5').candidate_digests,[e('M1').statement_sha256,hex(inputDigest('peer',json('data/local.json')))]);
assert.equal(e('S4').bridge_root,tree.R5);
assert.equal(e('T3').matching_header_and_signature,true);
assert.notEqual(e('T3').receipt_sha256,e('T3').separate_bridge_sha256);
console.log(JSON.stringify({matched:results.length,results},null,2));
