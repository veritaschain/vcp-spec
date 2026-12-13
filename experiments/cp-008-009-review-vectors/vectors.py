"""Build CP-008/009 review vectors. Only public, deterministic test keys."""
import base64
import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

HERE = Path(__file__).resolve().parent
M = "VCP-CP008-WITNESS-1"
X = "VCP-CP009-EVENT-1"
MAX = 2**63 - 1
LIMIT = 2**31 - 1
T0 = 1791504000000000000
SOURCE = "lab-archive-1"
REG = b"reg/1\n"
NUM = b"ns/1 unix_no_leap\n"
RULE = b"row/1: retain price and label, verify approval, derive UTC\n"
TARGET = "lab-service"
ROLES = ("original", "approval", "witness", "producer", "anchor", "converter", "service")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(b):
    return hashlib.sha256(b).digest()


def hx(b):
    return sha(b).hex()


def normalize_order(v):
    if type(v) is dict:
        return {k: normalize_order(v[k]) for k in sorted(v, key=lambda s: s.encode("utf-16be"))}
    if type(v) is list:
        return [normalize_order(x) for x in v]
    require(v is None or type(v) in (str, bool), "no JSON numbers in this test profile")
    return v


def jcs(v):
    return json.dumps(normalize_order(v), ensure_ascii=False, separators=(",", ":")).encode()


def frame(profile, label, value):
    return (profile + "/" + label).encode("ascii") + b"\x00" + jcs(value)


def digest(profile, label, value):
    return hx(frame(profile, label, value))


def distinct(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate key")
    return obj


def read(name):
    return json.loads((HERE / name).read_bytes().decode(), object_pairs_hook=distinct)


def b64(b):
    return base64.b64encode(b).decode()


KEYS = {r: Ed25519PrivateKey.from_private_bytes(sha(("PUBLIC cp008-009 test/" + r).encode()))
        for r in ROLES}


def valid(role, data, signature):
    try:
        raw = base64.b64decode(signature, validate=True)
        if len(raw) != 64 or b64(raw) != signature:
            return False
        KEYS[role].public_key().verify(raw, data)
        return True
    except (ValueError, TypeError, InvalidSignature):
        return False


def sign(role, data):
    signature = b64(KEYS[role].sign(data))
    require(valid(role, data, signature), "signature self-check")
    return signature


def uint(s, lo=0, hi=MAX):
    require(type(s) is str and re.fullmatch(r"0|[1-9][0-9]{0,18}", s), "decimal")
    n = int(s)
    require(lo <= n <= hi, "range")
    return n


def iso(ns):
    seconds, fraction = divmod(uint(ns), 10**9)
    instant = datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=seconds)
    return instant.strftime("%Y-%m-%dT%H:%M:%S") + f".{fraction:09d}Z"


def branch(left, right):
    return sha(b"\x01" + left + right)


def tree(hex_digests):
    """Split at the largest power of two below subtree size."""
    leaves = [sha(b"\x00" + bytes.fromhex(d)) for d in hex_digests]
    require(leaves, "empty event batch")

    @lru_cache(None)
    def root(start, n):
        if n == 1:
            return leaves[start]
        k = 1 << ((n - 1).bit_length() - 1)
        return branch(root(start, k), root(start + k, n - k))

    def path(start, n, i):
        if n == 1:
            return []
        k = 1 << ((n - 1).bit_length() - 1)
        if i < k:
            return path(start, k, i) + [root(start + k, n - k).hex()]
        return path(start + k, n - k, i - k) + [root(start, k).hex()]

    return root(0, len(leaves)).hex(), [path(0, len(leaves), i) for i in range(len(leaves))]


def prove(event_hash, index, count, path, root):
    """RFC 9162 §2.1.3.2. Caller authenticates count and root first."""
    try:
        last = uint(count, 1, LIMIT) - 1
        pos = uint(index, 0, last)
        if not isinstance(path, list) or not all(
                re.fullmatch("[0-9a-f]{64}", v) for v in [event_hash, root] + path):
            return False
        acc = sha(b"\x00" + bytes.fromhex(event_hash))
        for sibling in path:
            if last == 0:
                return False
            other = bytes.fromhex(sibling)
            if pos & 1 or pos == last:
                acc = branch(other, acc)
                while pos and not pos & 1:
                    pos >>= 1
                    last >>= 1
            else:
                acc = branch(acc, other)
            pos >>= 1
            last >>= 1
        return last == 0 and acc.hex() == root
    except (ValueError, TypeError):
        return False


def artifact(role, name, raw):
    return dict(Role=role, ArtifactID=name, Digest=hx(raw))


def archive(n):
    # Raw records and the batch attachment are local, non-VCP source formats.
    rows, entries, source = [], [], []
    for i, (price, label) in enumerate([("10.00", "東京"), ("10.0", "e\u0301"), ("0.01", "é")][:n]):
        old, ns = f"old-{i}", str(T0 + i)
        raw = f"{old}|{ns}|{price}|{label}\n".encode()
        approvals = [sign(k, raw) for k in ("original", "approval")]
        sigs = [artifact(k, f"{old}-{k}", base64.b64decode(s))
                for k, s in zip(("original", "approval"), approvals)]
        rows.append(dict(Raw=b64(raw), Original=approvals[0], Approval=approvals[1]))
        entries.append(dict(EventID=old, RecordDigest=hx(raw), Signatures=sigs))
        source.append(dict(EntryID=old, Artifacts=[artifact("record", old, raw)] + sigs))
    root, _ = tree([e["RecordDigest"] for e in entries])
    batch = [artifact("anchor", "root", bytes.fromhex(root)), artifact("policy", "reg", REG)]
    source.append(dict(EntryID="@batch", Artifacts=batch))
    return rows, dict(Entries=entries, BatchArtifacts=batch), source, root


def witness(n):
    rows, manifest, _, root = archive(n)
    s = dict(Profile=M, StatementID=f"w-{n}", WitnessID="custodian", KeyID="witness",
             SourceProfile=SOURCE, ProducerID="issuer", StreamID="original-stream",
             BatchID=f"archive-{n}", TreeScheme="lab-6962", SourceRoot=root,
             ManifestDigest=digest(M, "manifest", manifest), EventCount=str(n),
             FirstEventID="old-0", LastEventID=f"old-{n-1}", PolicyID="reg",
             PolicyDigest=hx(REG), ClaimedAtNs=str(T0 + 100), TargetID=TARGET)
    env = dict(Statement=s, Signature=sign("witness", frame(M, "sign", s)))
    return dict(SourceRows=rows, Wire=dict(SourceManifest=manifest, Envelope=env),
                ExternalInput=digest(M, "external", env))


def binding(name, raw):
    return dict(PolicyID=name, PolicyVersion="1", PolicyDigest=hx(raw))


SCHEMA = hx((HERE / "cp009.schema.json").read_bytes())
CTX = dict(ContractID=X, SchemaDigest=SCHEMA, RegistrationPolicyBinding=binding("reg", REG),
           NumericPolicyBinding=binding("ns", NUM))


def event(i, previous=None, plan=None, row=None):
    name = f"new-{i}" if plan else f"cap-{i}"
    ns, price, label = str(T0 + i), "42.50", "standalone"
    origin, mode, approval = dict(Kind="capture"), "none", None
    if plan:
        raw = base64.b64decode(row["Raw"])
        old, ns, price, label = raw.decode().removesuffix("\n").split("|")
        require(valid("approval", raw, row["Approval"]), "original approval")
        require(valid("original", raw, row["Original"]), "original record")
        origin = dict(Kind="derived", PlanDigest=plan, SourceEntryID=old)
        mode, approval = ("start" if i == 0 else "linked"), row["Approval"]
    header = dict(ActorID="producer", ChainID="target" if plan else "capture",
                  EventID=name, EventType="LAB", TimestampInt=ns, TimestampISO=iso(ns), PolicyID="reg")
    body = dict(**CTX, Header=header, Payload=dict(Price=price, Label=label, Approval=approval),
                PolicyIdentification={"PolicyID": "reg"} if plan else None, Origin=origin,
                ChainMode=mode, PreviousEventHash=previous)
    st = dict(ContractID=X, EventHash=digest(X, "event", body), ActorID=header["ActorID"],
              ChainID=header["ChainID"], EventID=name, KeyID="producer")
    return dict(EventCommitment=body, EventStatement=st, Signature=sign("producer", frame(X, "event-sign", st)))


def batch(packages):
    ids = [p["EventStatement"]["EventID"] for p in packages]
    require(len(ids) == len(set(ids)), "duplicate event")
    root, paths = tree([p["EventStatement"]["EventHash"] for p in packages])
    chain = packages[0]["EventStatement"]["ChainID"]
    a = dict(ContractID=X, BatchID=f"{chain}-{len(ids)}", ActorID="producer", ChainID=chain,
             KeyID="anchor", MerkleRoot=root, EventCount=str(len(ids)), FirstEventID=ids[0],
             LastEventID=ids[-1], OutputDigest=digest(X, "output-list", packages),
             RegistrationPolicyBinding=CTX["RegistrationPolicyBinding"],
             NumericPolicyBinding=CTX["NumericPolicyBinding"], RecordedAtNs=str(T0 + 1000), TargetID=TARGET)
    env = dict(AnchorStatement=a, Signature=sign("anchor", frame(X, "anchor-sign", a)))
    return dict(Wire=dict(Packages=packages, AnchorEnvelope=env), Paths=paths,
                ExternalInput=digest(X, "external", env))


def migration():
    rows, _, source, _ = archive(3)
    mapping = [dict(SourceEntryID=e["EntryID"], EventID=f"new-{i}") for i, e in enumerate(source[:-1])]
    plan = dict(**CTX, SourceDigest=digest(X, "source-list", source), SourceContractID=SOURCE,
                RuleDigest=hx(RULE), ChainID="target", Mapping=mapping)
    pid = digest(X, "plan", plan)
    items, previous, report = [], None, ""
    for i, row in enumerate(rows):
        package = event(i, previous, pid, row)
        previous = package["EventStatement"]["EventHash"]
        items.append(package)
        old = base64.b64decode(row["Raw"]).decode().removesuffix("\n")
        f = package["EventCommitment"]
        report += (old + f"|{f['Header']['EventID']}|{f['Header']['TimestampInt']}|"
                   f"{f['Payload']['Price']}|{f['Payload']['Label']}|ns-to-ns|price-as-text|exact|lab-only\n")
    result = batch(items)
    statement = dict(ContractID=X, SourceDigest=plan["SourceDigest"], PlanDigest=pid,
                     OutputDigest=result["Wire"]["AnchorEnvelope"]["AnchorStatement"]["OutputDigest"],
                     AnchorInputDigest=result["ExternalInput"], ConverterID="migration-lab",
                     KeyID="converter", ClaimedAtNs=str(T0 + 2000), ReportDigest=hx(report.encode()))
    result.update(SourceRows=rows, Report=report)
    result["Wire"].update(SourceManifest=source, DerivationPlan=plan, Attestation=dict(
        MigrationStatement=statement, Signature=sign("converter", frame(X, "migration-sign", statement))))
    return result


SIZES = [*range(1, 66), 127, 128, 129, 255, 256, 257]


def build():
    events = [event(i) for i in range(max(SIZES))]
    checks = []
    for n in SIZES:
        b = batch(events[:n])
        env = b["Wire"]["AnchorEnvelope"]
        a = env["AnchorStatement"]
        require(valid("anchor", frame(X, "anchor-sign", a), env["Signature"]), "anchor")
        for i, path in enumerate(b["Paths"]):
            h = events[i]["EventStatement"]["EventHash"]
            require(prove(h, str(i), a["EventCount"], path, a["MerkleRoot"]), "membership")
        checks.append([str(n), a["MerkleRoot"], hx(jcs(b["Paths"])), b["ExternalInput"]])
    return dict(Keys={k: b64(sk.public_key().public_bytes_raw()) for k, sk in KEYS.items()},
                Witness1=witness(1), Witness3=witness(3), Capture=batch(events[:1]),
                Migration=migration(), Trees=checks)
