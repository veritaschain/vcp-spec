# Review of regulatory and standards references

**Recorded:** 25 December 2026 (JST). **State:** first-party, AI-assisted
review notes. No specification text, schema, tag or requirement is changed.
The review has not been independently reviewed.

**Reviewed:** `main` at `05147b7e432cc5df8d8b8af5ad7288af973f8e9e`. Dated
records were treated as records of their date. `benchmark/SCORING.md` was
not edited: its digest is pinned and `benchmark/README.md` already carries
the 27 November note on the business-clock reference.

The same review is recorded for VAP in `veritaschain/vap-spec`,
`maintenance/2026-12-25/regulatory-reference-review.md`.

## 1. Sources read

"Read" means the text itself was retrieved on 25 December 2026 (JST).

| Source | What was read |
| --- | --- |
| [Delegated Regulation (EU) 2025/1155][r1155] (OJ L, 3.11.2025) | Articles 11–16, 25 and 26; Annex IV, Tables 1 and 2; Annex V |
| [SEC, File No. S7-2026-40][sec] | The SEC's page for the proposed rule: release and file numbers, issue date, comment deadline, summary |
| [NIST IR 8547][ir8547] (final, 27 October 2026) | §2.1.1, §3.2.2, §4.1.1 (Table 2) |
| [NIST, Post-Quantum Cryptography project page][nistpqc] | Whole page |

Not read: the SEC release itself (Release No. 34-106950); any corrigendum to
Delegated Regulation (EU) 2025/1155; the text of
[Delegated Regulation (EU) 2026/1763][r1763], which amends it as regards the
OTC derivatives consolidated tape.

## 2. EU business-clock synchronisation

What the OJ text says:

| Provision | Content |
| --- | --- |
| Article 25 | Delegated Regulation (EU) 2017/574 (RTS 25) is repealed with effect from 2 March 2026; references to it are read as references to the new Regulation under the correlation table in Annex V |
| Article 26 | Articles 11–16 apply from 2 March 2026 |
| Article 11 | Applies to operators of trading venues and their members, participants or users, systematic internalisers, designated publishing entities (DPEs), approved publication arrangements (APAs) and consolidated tape providers (CTPs). Reference time is UTC |
| Article 12, Annex IV Table 1 | Trading venues and systematic internalisers, by gateway-to-gateway latency. Above 1 millisecond: maximum divergence 1 millisecond, granularity 1 millisecond or better. 1 millisecond or less: maximum divergence 100 microseconds, granularity 0.1 microseconds or better. Voice, human-intervention request-for-quote and negotiated-transaction systems: 1 second |
| Article 13, Annex IV Table 2 | Members, participants or users. High-frequency algorithmic trading technique: maximum divergence 100 microseconds, granularity 0.1 microseconds or better. Voice trading, request-for-quote systems where the response requires human intervention or that do not allow algorithmic trading, negotiated transactions: 1 second, granularity 1 second or better. No other row |
| Articles 14, 15 | DPEs, APAs and CTPs: 1 millisecond, granularity 1 millisecond or better |
| Article 16 | A system of traceability to UTC, documented; the point at which the timestamp is applied identified and consistent; reviewed at least once a year |

Differences from RTS 25 that touch VCP text:

1. **Granularity for high-frequency trading.** RTS 25 required 1 microsecond
   or better. Annex IV requires 0.1 microseconds or better. The §8.1.2
   example records nanosecond precision, which is finer than either figure;
   its line "exceeds RTS 25 microsecond requirement" names the old figure.
2. **No general 1 millisecond class for members.** RTS 25, Table 2, had a row
   for any other trading activity at 1 millisecond. Annex IV, Table 2, as
   published in the OJ HTML text, has none. The §8.1.1 row "MiFID II RTS 25
   (general)" and the §8.1.2 line "NTP synced (~1ms) - acceptable for general
   trading" rest on that row. Whether its absence is intended, and how
   non-high-frequency algorithmic trading by members is to be read, is a
   legal question this note does not answer.
3. **Wider scope.** Systematic internalisers, DPEs, APAs and CTPs are now
   covered.

These are recorded in the v1.2 known issues and in the notes of the v1.3
working draft. Neither text is changed.

## 3. SEC Rule 17a-4 in the §2.2.3 NOTE

The §2.2.3 NOTE lists "MiFID II RTS 25, SEC Rule 17a-4, or equivalent clock
synchronization requirements". §12 describes Rule 17a-4 / 18a-6 as electronic
recordkeeping (WORM or audit-trail alternative). The NOTE therefore groups a
recordkeeping rule with clock-synchronisation rules. Recorded as a known
issue; the v1.3 working draft carries the same wording.

## 4. CAT Rule 613

On 20 November 2026 the SEC proposed to rescind Rule 613 of Regulation NMS
and to add a new Rule 17a-26, under which substantially the same information
would be recorded and reported to the Commission or its designee
(Release No. 34-106950, File No. S7-2026-40; comments due 25 January 2027).
It is a proposal and Rule 613 remains in force. §8.1.1, the §9.1.3 NOTE and
§12 name Rule 613. The comment deadline is the next date to check.

## 5. Post-quantum references

- **FIPS 206.** §1.5.1 describes `FALCON512` as "FN-DSA (FIPS 206, draft)".
  NIST has published FIPS 203, 204 and 205. Its project page says
  standardization of the Falcon signature algorithm is under way, and NIST
  IR 8547 §2.1.1 says NIST is developing a FIPS for it. Neither records a
  published draft. Secondary trackers dated December 2026 say that no initial
  public draft has been released; the CSRC publication list was not searched.
- **Ed25519.** NIST IR 8547, Table 2, lists EdDSA at 128 bits or more of
  classical security strength as deprecated after 2030 and disallowed after
  2035. §3.2.2 says that verifying a dual signature requires every component
  signature to verify. VCP keeps `Ed25519` as the DEFAULT and Appendix E's
  PQC fields are optional, with no verification rule for the pair. The
  existing preparation note
  [long-term-evidence-renewal-inputs-2026-12-05.md](../../proposals/integrity-2026-10-24/long-term-evidence-renewal-inputs-2026-12-05.md)
  already cites the report; this review adds it to the v1.2 known issues so
  that VCP and VAP record the same source.

[r1155]: https://eur-lex.europa.eu/eli/reg_del/2025/1155/oj
[r1763]: https://eur-lex.europa.eu/eli/reg/2026/1763/oj
[sec]: https://www.sec.gov/rules-regulations/2026/11/s7-2026-40
[ir8547]: https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf
[nistpqc]: https://csrc.nist.gov/projects/post-quantum-cryptography
