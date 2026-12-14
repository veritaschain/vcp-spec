// Independent Go implementation of the restricted supplemental research corpus.
// The oracle is not loaded by this verifier. This is not a complete SCITT implementation.
package main

import (
    "bytes"
    "crypto/ed25519"
    "crypto/sha256"
    "encoding/hex"
    "encoding/json"
    "fmt"
    "log"
    "os"

    "github.com/fxamacker/cbor/v2"
)

const hintLabel int64 = -65537
var dec cbor.DecMode

type signedRecord struct { Body, Signature string }
type fixture struct {
    Case string
    Variant string
    Statement string
    Receipt string
    Issuer string `json:"issuer_key"`
    Archive string `json:"archive_key"`
    Authority string `json:"key_authority"`
    Allowlist []string
    Mode string
    Configured string `json:"configured_method"`
    Trial string `json:"diagnostic_trial"`
    Rules []signedRecord
    KeyRecord signedRecord `json:"key_record"`
}
type record struct {
    Kind, Service, Rule, Epoch, Method, Preprocessing, Kid, Status string
    Entry string `json:"entry_sha256"`
    Receipt string `json:"receipt_sha256"`
    Key string `json:"public_key"`
}
type envelope struct {
    Protected, Payload, Signature, Entry []byte
    Claims map[int64]string
    Kid []byte
    Content string
    VDS int
    Hint string
    HasHint bool
    Unprotected map[int64]cbor.RawMessage
}
type proof struct {
    _ struct{} `cbor:",toarray"`
    Size, Index uint64
    Path [][]byte
}
type selectedRule struct { Rule, Epoch, Method string }

func require(ok bool, why string) {
    if !ok { log.Fatal(why) }
}
func must(err error) {
    if err != nil { log.Fatal(err) }
}
func unhex(s string) []byte {
    b, err := hex.DecodeString(s); must(err); return b
}
func hash(parts ...[]byte) []byte {
    h := sha256.New()
    for _, p := range parts { h.Write(p) }
    return h.Sum(nil)
}
func digest(b []byte) string { return hex.EncodeToString(hash(b)) }

func parse(wire []byte, detached bool) (envelope, error) {
    var out envelope
    bad := func(reason string) (envelope, error) { return out, fmt.Errorf("%s", reason) }
    if len(wire) > 65536 || !bytes.HasPrefix(wire, []byte{0xd2, 0x84}) { return bad("outer form") }
    var fields []cbor.RawMessage
    if dec.Unmarshal(wire[1:], &fields) != nil || len(fields) != 4 { return bad("array") }
    for _, f := range fields { if len(f) == 0 { return bad("missing field") } }
    if fields[0][0]>>5 != 2 || fields[1][0]>>5 != 5 || fields[3][0]>>5 != 2 { return bad("Sign1 fields") }
    if detached {
        if !bytes.Equal(fields[2], []byte{0xf6}) { return bad("detached payload") }
    } else {
        if fields[2][0]>>5 != 2 || dec.Unmarshal(fields[2], &out.Payload) != nil { return bad("embedded payload") }
    }
    if dec.Unmarshal(fields[0], &out.Protected) != nil || len(out.Protected) == 0 || out.Protected[0]>>5 != 5 ||
       dec.Unmarshal(fields[3], &out.Signature) != nil || len(out.Signature) != ed25519.SignatureSize {
        return bad("protected or signature")
    }
    // Decode nested maps with duplicate-map-key detection before reading raw fields.
    var checked map[any]any
    if dec.Unmarshal(out.Protected, &checked) != nil || dec.Unmarshal(fields[1], &checked) != nil { return bad("maps") }
    var ph map[int64]cbor.RawMessage
    if dec.Unmarshal(out.Protected, &ph) != nil || dec.Unmarshal(fields[1], &out.Unprotected) != nil { return bad("header map") }
    var alg int
    if dec.Unmarshal(ph[1], &alg) != nil || alg != -8 || dec.Unmarshal(ph[4], &out.Kid) != nil ||
       dec.Unmarshal(ph[15], &out.Claims) != nil || out.Claims[1] == "" || out.Claims[2] == "" {
        return bad("protected fields")
    }
    if detached {
        if dec.Unmarshal(ph[395], &out.VDS) != nil { return bad("VDS") }
    } else if dec.Unmarshal(ph[3], &out.Content) != nil { return bad("content type") }
    if h, ok := ph[hintLabel]; ok {
        out.HasHint = true
        if dec.Unmarshal(h, &out.Hint) != nil { return bad("local rule hint") }
    }
    out.Entry = append([]byte{0xd2, 0x84}, fields[0]...)
    out.Entry = append(out.Entry, 0xa0)
    out.Entry = append(out.Entry, fields[2]...)
    out.Entry = append(out.Entry, fields[3]...)
    return out, nil
}

func signatureValid(key string, signature, message []byte) bool {
    k := unhex(key)
    require(len(k) == ed25519.PublicKeySize, "malformed fixture authority key")
    return ed25519.Verify(ed25519.PublicKey(k), message, signature)
}
func message(p, payload []byte) []byte {
    b, err := cbor.Marshal([]any{"Signature1", p, []byte{}, payload})
    must(err)
    return b
}
func authenticated(e signedRecord, key string) record {
    body := unhex(e.Body)
    require(signatureValid(key, unhex(e.Signature), body), "fixture authority signature invalid")
    var r record
    must(json.Unmarshal(body, &r))
    return r
}
func rootFor(entry []byte, method string, p proof) ([]byte, error) {
    if p.Size == 0 || p.Size > 1024 || p.Index >= p.Size || len(p.Path) > 32 ||
       (method != "A1" && method != "A2") { return nil, fmt.Errorf("proof or method bounds") }
    if method == "A2" { entry = hash(entry) }
    r := hash([]byte{0}, entry)
    fn, sn := p.Index, p.Size-1
    for _, node := range p.Path {
        if len(node) != 32 || sn == 0 { return nil, fmt.Errorf("proof shape") }
        if fn&1 == 1 || fn == sn {
            r = hash([]byte{1}, node, r)
            for fn != 0 && fn&1 == 0 { fn >>= 1; sn >>= 1 }
        } else { r = hash([]byte{1}, r, node) }
        fn >>= 1; sn >>= 1
    }
    if sn != 0 { return nil, fmt.Errorf("incomplete proof") }
    return r, nil
}

func evaluate(f fixture) map[string]any {
    raw, wire := unhex(f.Statement), unhex(f.Receipt)
    out := map[string]any{
        "case": f.Case, "variant": f.Variant,
        "statement_sha256": digest(raw), "receipt_sha256": digest(wire),
        "entry_sha256": "", "issuer_signature": "not_checked",
        "receipt_math": "not_checked", "computed_root": "", "matching_rules": 0,
        "position_and_size": "unassessed", "issuance_time": "unassessed",
        "history_consistency": "unassessed", "source_completeness": "unassessed",
        "local_vcp_batch_integrity": "unassessed",
    }
    finish := func(s string) map[string]any { out["outcome"] = s; return out }
    h, err := parse(raw, false)
    if err != nil { return finish("rejected_restricted_input") }
    out["entry_sha256"] = digest(h.Entry)
    if h.Claims[1] != "https://issuer.example" || string(h.Kid) != "ISSUER" || h.Content != "application/json" {
        return finish("rejected_restricted_input")
    }
    if !signatureValid(f.Issuer, h.Signature, message(h.Protected, h.Payload)) {
        out["issuer_signature"] = "invalid"; return finish("rejected_issuer_signature")
    }
    out["issuer_signature"] = "valid"
    r, err := parse(wire, true)
    if err != nil || r.VDS != 1 || string(r.Kid) != "K1" || r.Claims[2] != h.Claims[2] {
        return finish("rejected_restricted_input")
    }
    service := r.Claims[1]
    var proofs map[int64][][]byte
    if dec.Unmarshal(r.Unprotected[396], &proofs) != nil || len(proofs[-1]) != 1 {
        return finish("rejected_restricted_input")
    }
    var p proof
    if dec.Unmarshal(proofs[-1][0], &p) != nil { return finish("rejected_restricted_input") }
    key := authenticated(f.KeyRecord, f.Authority)
    if key.Kind != "receipt-key" || key.Service != service || key.Kid != "K1" || key.Receipt != digest(wire) {
        return finish("context_insufficient_key")
    }
    root, err := rootFor(h.Entry, f.Trial, p)
    if err != nil { return finish("rejected_restricted_input") }
    out["computed_root"] = hex.EncodeToString(root)
    out["receipt_math"] = "invalid"
    if signatureValid(key.Key, r.Signature, message(r.Protected, root)) { out["receipt_math"] = "valid" }
    allowed := false
    for _, s := range f.Allowlist { if s == service { allowed = true } }
    if !allowed { return finish("rejected_service") }
    if key.Status == "compromised" { return finish("context_insufficient_key") }
    if key.Status != "current" && key.Status != "retired" { return finish("rejected_restricted_input") }
    if r.HasHint && r.Hint != "A1" && r.Hint != "A2" { return finish("context_insufficient_rule") }

    applicable := map[selectedRule]bool{}
    for _, signed := range f.Rules {
        d := authenticated(signed, f.Archive)
        if d.Kind != "entry-rule" || d.Service != service || d.Preprocessing != "restricted-E-v1" { continue }
        matches := d.Entry == digest(h.Entry)
        if f.Mode == "receipt" { matches = d.Receipt == digest(wire) }
        if matches { applicable[selectedRule{d.Rule, d.Epoch, d.Method}] = true }
    }
    if f.Mode == "preconfigured" {
        applicable = map[selectedRule]bool{{f.Configured, "preconfigured", f.Configured}: true}
    }
    count, conflict := 0, false
    for rule := range applicable {
        candidate, err := rootFor(h.Entry, rule.Method, p)
        if err != nil { return finish("rejected_restricted_input") }
        if signatureValid(key.Key, r.Signature, message(r.Protected, candidate)) { count++ }
        if f.Configured != "" && f.Configured != rule.Method { conflict = true }
    }
    out["matching_rules"] = count
    if len(applicable) == 0 { return finish("context_insufficient_rule") }
    if conflict { return finish("rejected_context_conflict") }
    if len(applicable) != 1 { return finish("context_ambiguous_rule") }
    if count == 1 { return finish("verified_inclusion") }
    return finish("rejected_receipt_proof_or_signature")
}

func main() {
    log.SetFlags(0)
    require(len(os.Args)==2, "usage: go run ./extra <fixture-json>")
    var err error
    dec, err = (cbor.DecOptions{
        DupMapKey: cbor.DupMapKeyEnforcedAPF,
        IndefLength: cbor.IndefLengthForbidden,
        MaxNestedLevels: 16, MaxArrayElements: 1024, MaxMapPairs: 1024,
    }).DecMode()
    must(err)
    raw, err := os.ReadFile(os.Args[1]); must(err)
    var fixtures []fixture
    must(json.Unmarshal(raw, &fixtures))
    out := make([]map[string]any, 0, len(fixtures))
    for _, f := range fixtures { out = append(out, evaluate(f)) }
    b, err := json.MarshalIndent(out, "", "  "); must(err)
    fmt.Println(string(b))
}
