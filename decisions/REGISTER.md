# VCP change-proposal register

Procedure: [VCP-PROC-001](../CHANGE-CONTROL.md) (interim). "Adopted" has the meaning in §7 of that procedure: an accepted decision record is merged.

The initial assignments take effect when [VCP-DR-2026-001](VCP-DR-2026-001.md) is merged into `main` with a decision of Accepted. That decision covers VCP-CP-2026-001 only. Each other proposal requires its own decision.

| ID | Title | Source | Proposed class | Status | Decision record |
|---|---|---|---|---|---|
| VCP-CP-2026-001 | Interim change-control procedure | [CHANGE-CONTROL.md](../CHANGE-CONTROL.md) | M | [Review closed in #26](https://github.com/veritaschain/vcp-spec/issues/26#issuecomment-7555648016) at 2026-12-09 15:12 UTC. Accepted without changes on 2026-12-09 (UTC). Effective on merge of the decision record. | [VCP-DR-2026-001](VCP-DR-2026-001.md) |
| VCP-CP-2026-002 | Normative precedence: annex, normative text, JSON Schema, examples, translations | [proposals/precedence-2026-11-08/](../proposals/precedence-2026-11-08/README.md) | P | [Review closed](https://github.com/veritaschain/vcp-spec/issues/27#issuecomment-7667101992) on 2026-12-13 06:00:12 UTC. Accepted without changes on 2026-12-13 (UTC). Final class M. Adoption on merge of the decision record. | [VCP-DR-2026-002](VCP-DR-2026-002.md) |
| VCP-CP-2026-003 | Integrity-layer technical errata notices (Merkle construction, AnchorRecord coverage, exact numbers) | [technical-errata-draft.md](../proposals/integrity-2026-10-24/technical-errata-draft.md), PR #3 | P / S | [Public review in #51](https://github.com/veritaschain/vcp-spec/issues/51#issuecomment-7667227057) from 2026-12-13 06:11 UTC, closes no earlier than 2026-12-27 06:11 UTC. §§3–4 P / S, §5 P. Notices only. | — |
| VCP-CP-2026-004 | Integrity byte contract and migration | [normative-change-draft.md](../proposals/integrity-2026-10-24/normative-change-draft.md), PR #4 | X (with separable M parts) | Parent draft. Separate reviews in CP-2026-008 and CP-2026-009. | — |
| VCP-CP-2026-005 | Numeric-field inventory | [proposals/numeric-fields-2026-10-25/](../proposals/numeric-fields-2026-10-25/) | input to CP-2026-004 | Draft | — |
| VCP-CP-2026-006 | Native field layout and migration | [proposals/native-layout-migration-2026-10-25/](../proposals/native-layout-migration-2026-10-25/) | M / X | Draft | — |
| VCP-CP-2026-007 | VCP v1.2.1 errata scope (triage of the v1.2 known issues) | [triage draft](../proposals/v1.2.1-errata-triage-2026-11-10/README.md) | P scope proposed; byte/schema changes require separate M/X classification | Draft; no public review opened | — |
| VCP-CP-2026-008 | Optional detached witness for retained evidence | [Pinned proposal](https://github.com/veritaschain/vcp-spec/blob/a47ab58df57993f8567a130ceabd9b257ee91d28/proposals/integrity-split-2026-12-13/VCP-CP-2026-008.md), [#54](https://github.com/veritaschain/vcp-spec/issues/54) | M | [Public review](https://github.com/veritaschain/vcp-spec/issues/54#issuecomment-7667596157) from 2026-12-13 06:41 UTC, closes no earlier than 2027-01-12 06:41 UTC (30 days). | — |
| VCP-CP-2026-009 | Versioned event commitments and evidence-preserving migration | [Pinned proposal](https://github.com/veritaschain/vcp-spec/blob/4a2efd2249447e71844bd70faa753317eb319ed5/proposals/integrity-split-2026-12-13/VCP-CP-2026-009.md), [#55](https://github.com/veritaschain/vcp-spec/issues/55) | X | [Public review](https://github.com/veritaschain/vcp-spec/issues/55#issuecomment-7667596809) from 2026-12-13 06:41 UTC, closes no earlier than 2027-02-11 06:41 UTC (60 days). | — |

## Notes

- **Concurrent reviews.** Reviews of CP-2026-002 and later may open while CP-2026-001 is under review. Decisions on them are recorded only after VCP-DR-2026-001 accepts the procedure. A review opened under the proposed text restarts if the accepted procedure changes its class or period.
- **CP-2026-002 goes first.** Its outcome decides whether the Merkle example corrections in CP-2026-003 are class P (example corrected to match "MUST follow RFC 6962") or class M (new tree-scheme identifier).
- **CP-2026-003 is marked P / S** because the Merkle and AnchorRecord findings describe ways a verifier may accept a modified batch count. Those findings are already public, so they are reviewed in public (VCP-PROC-001 §6.3).
- **CP-2026-004 split.** The original draft remains available for provenance. [CP-2026-008](https://github.com/veritaschain/vcp-spec/issues/54) covers an optional detached witness (M). [CP-2026-009](https://github.com/veritaschain/vcp-spec/issues/55) covers the new event contract and migration (X). Each requires its own decision. Neither review changes CP-2026-003.
