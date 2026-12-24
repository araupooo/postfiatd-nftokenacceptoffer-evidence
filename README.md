# Postfiatd NFTokenAcceptOffer evidence pack

NFTokenAcceptOffer transactor rules at a pinned commit:
transaction format and featureNonFungibleTokensV1 gate,
universal-only flags, ltNFTOKEN_OFFER ledger object,
preflight direct/brokered mode shape and broker-fee
presence, preclaim offer loading and brokered
token/asset/loop/destination/broker-fee cross-checks,
per-offer type/ownership/funds/trustline checks,
transfer-fee issuer trustline rules, apply offer
deletion, direct royalty split, brokered
broker-then-royalty-on-remainder-then-seller order,
payment post-checks, buyer reserve, and result codes.
Evidence: `evidence/2026-12-25-nftokenacceptoffer/`
(REPORT.md, INDEX.md, harness/model.py,
scripts/verify-upstream-pin.sh, unedited logs,
MANIFEST.sha256, clean-clone transcript archived in repo;
the clean-clone check also runs in CI). CI: harness,
upstream pin, manifest, tamper detection, clean clone;
separate tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack: harness result and
digest, manifest and tamper checks, and clean-clone
evidence.
