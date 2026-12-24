# Postfiatd NFTokenAcceptOffer evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd.
[ESTIMASI] No live-network quantities are estimated.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. NFTokenAcceptOffer.cpp/.h and
Transactor.h are transactor-detail files unless pathed.

## A1. Transactor, format, flags, feature gate

[FAKTA] `ttNFTOKEN_ACCEPT_OFFER` is transaction type 29,
delegatable, gated on `featureNonFungibleTokensV1`, with
`sfNFTokenBuyOffer`, `sfNFTokenSellOffer`, and
`sfNFTokenBrokerFee` all optional
(`include/xrpl/protocol/detail/transactions.macro:394-402`).
The class derives from `Transactor`, uses a `Normal`
consequences factory, and declares `getFlagsMask`,
`preflight`, `preclaim`, and `doApply`; private helpers are
`pay`, `acceptOffer`, a declared-but-not-defined-in-the-.cpp
`bridgeOffers`, and `transferNFToken`
(`NFTokenAcceptOffer.h:28-65`; brokered apply is inline in
`doApply`, A6).
[FAKTA] The gate runs before the transactor's own
preflight: `invokePreflight` returns `temDISABLED` when the
transaction type's feature is not enabled, then when
`checkExtraFeatures` fails, then flag-mask preflight, then
`T::preflight` (`Transactor.h:412-431`).
NFTokenAcceptOffer declares no `checkExtraFeatures`
override (`NFTokenAcceptOffer.h:28-65`), so the base
implementation returning `true` applies
(`Transactor.h:375-379`); the macro feature is therefore
the only feature gate at preflight entry. Later branches
additionally consult `fixNFTokenNegOffer`,
`fixNonFungibleTokensV1_2`, `fixEnforceNFTokenTrustline`,
`fixEnforceNFTokenTrustlineV2`, and `fixNFTokenReserve`
(A4-A7). Those fixes and `featureNonFungibleTokensV1` are
declared supported (the V1 feature and the negative-offer
fix as obsolete, the rest default-yes)
(`include/xrpl/protocol/detail/features.macro:48,70,80,89,139,141`);
that declaration alone does not establish enablement on
any live network.
[FAKTA] Flags are universal-only: `getFlagsMask` returns
`tfNFTokenAcceptOfferMask` (`NFTokenAcceptOffer.cpp:30-34`),
which is `~tfUniversal`
(`include/xrpl/protocol/TxFlags.h:237-238`), and
`tfUniversal` is `tfFullyCanonicalSig | tfInnerBatchTxn`
(`TxFlags.h:60-63`). Any other flag bit is rejected by
flag-mask preflight before `T::preflight`
(`Transactor.h:425-428`).
[FAKTA] Field numbers: `sfNFTokenID` UINT256 field 10,
`sfNFTokenBuyOffer` UINT256 field 28,
`sfNFTokenSellOffer` UINT256 field 29,
`sfNFTokenBrokerFee` AMOUNT field 19
(`include/xrpl/protocol/detail/sfields.macro:194,214-215,270`).
No `calculateBaseFee` override is declared
(`NFTokenAcceptOffer.h:28-65`), so no owner-reserve base
fee is added by this transactor.

## A2. Offer ledger object

[FAKTA] An offer is `ltNFTOKEN_OFFER` (0x0037) with
required `sfOwner`, `sfNFTokenID`, `sfAmount`,
`sfOwnerNode`, `sfNFTokenOfferNode`, `sfPreviousTxnID`,
`sfPreviousTxnLgrSeq`, and optional `sfDestination`,
`sfExpiration`
(`include/xrpl/protocol/detail/ledger_entries.macro:45-55`).
[FAKTA] Sell versus buy is the `lsfSellNFToken` ledger
flag, 0x00000001 (`include/xrpl/protocol/LedgerFormats.h:180`):
preclaim requires a buy offer to lack it and a sell offer
to carry it (A5), and direct apply derives seller/buyer
from it (A6).
[FAKTA] The token ID itself encodes the transfer fee and
issuer used for the royalty: flags in bytes 0-1
(`flagCreateTrustLines` = 0x0004), transfer fee in bytes
2-3, issuer account from byte 4
(`include/xrpl/protocol/nft.h:53-73,119-123`). The fee is
in basis-point-like units converted by
`transferFeeAsRate` to `Rate{fee * 10000}`
(`include/xrpl/protocol/Rate.h:95-98`;
`src/libxrpl/protocol/Rate2.cpp:45-48`), so fee 10000 is a
10% cut and fee 50000 is 50% (the brokered comment states
the issuer can take up to 50% of the remainder,
`NFTokenAcceptOffer.cpp:556-559`).

## A3. Preflight: mode shape and broker fee presence

[FAKTA] At least one of buy/sell offer must be present,
else `temMALFORMED` (`NFTokenAcceptOffer.cpp:39-44`).
[FAKTA] `sfNFTokenBrokerFee` must not be present in direct
mode (exactly one offer) and, in brokered mode (both
offers), must be greater than zero; either violation is
`temMALFORMED` (`NFTokenAcceptOffer.cpp:46-55`). A positive
broker fee with both offers, or either direct mode without
a broker fee, returns `tesSUCCESS`
(`NFTokenAcceptOffer.cpp:57`). Preflight checks nothing
about offer existence, amounts, or asset match; those are
preclaim (A4-A5). [ANALISIS] Mode is therefore determined
purely by which optional fields are present: buy-only or
sell-only is direct, both is brokered.

## A4. Preclaim: offer loading, brokered cross-checks

[FAKTA] Each named offer is loaded first, buy before sell,
and the first error returns immediately
(`NFTokenAcceptOffer.cpp:63-94`): a zero ID or a missing
`ltNFTOKEN_OFFER` is `tecOBJECT_NOT_FOUND`, an expired
offer (`sfExpiration` passed) is `tecEXPIRED`, and a
negative offer amount is `temBAD_OFFER` only when
`fixNFTokenNegOffer` is enabled; without that fix the
negative amount passes this loader check
(`NFTokenAcceptOffer.cpp:65-87`).
[FAKTA] Brokered cross-checks run next, in source order
(`NFTokenAcceptOffer.cpp:96-182`): different `sfNFTokenID`
or different amount issue between the offers is
`tecNFTOKEN_BUY_SELL_MISMATCH` (100-105); under
`fixNonFungibleTokensV1_2`, identical buy/sell owners (a
loop back to the current owner) is
`tecCANT_ACCEPT_OWN_NFTOKEN_OFFER`, while pre-fix that
loop passes this check (107-111); sell amount above buy
amount is `tecINSUFFICIENT_PAYMENT`, sell equal to buy
passes (113-116).
[FAKTA] Brokered destinations: under
`fixNonFungibleTokensV1_2` each offer's `sfDestination`,
if present, must be the transaction submitter (the broker),
else `tecNO_PERMISSION`; pre-fix it may instead be the
counterparty offer owner or the submitter, else
`tecNFTOKEN_BUY_SELL_MISMATCH`
(`NFTokenAcceptOffer.cpp:118-144`).
[FAKTA] Broker fee economics: a broker-fee issue different
from the buy amount's issue is
`tecNFTOKEN_BUY_SELL_MISMATCH`; a broker fee greater than
or equal to the buy amount, or one leaving the seller
below the sell amount (`sell > buy - brokerFee`), is
`tecINSUFFICIENT_PAYMENT`; a fee exactly consuming the
spread (`sell == buy - brokerFee`) passes
(`NFTokenAcceptOffer.cpp:146-159`). The seller guarantee
is checked before the issuer's cut, per the comment at
146-149. For a non-native broker fee under
`fixEnforceNFTokenTrustlineV2`, the broker (submitter)
must pass trustline-authorized and deep-frozen checks,
whose results return unchanged (161-180).

## A5. Preclaim: per-offer checks and transfer-fee trustline

[FAKTA] Buy-offer block (`NFTokenAcceptOffer.cpp:184-261`):
a buy offer carrying `lsfSellNFToken` is
`tecNFTOKEN_OFFER_TYPE_MISMATCH` (186-187); accepting an
offer the submitter placed is
`tecCANT_ACCEPT_OWN_NFTOKEN_OFFER` (189-191); in direct
mode the submitter must own the token and must be the
offer's `sfDestination` if set, else `tecNO_PERMISSION`
(193-206). The buyer (offer owner) must fund the buy
amount, frozen balances read as zero, else
`tecINSUFFICIENT_FUNDS`; under `fixNonFungibleTokensV1_2`
this uses `accountFunds` (an IOU issuer may buy with its
own currency), pre-fix `accountHolds` (208-228). For a
non-native amount under `fixEnforceNFTokenTrustlineV2`,
the buy-offer owner must be trustline-authorized, and in
direct mode the submitter (the seller) must also be
authorized and not deep-frozen; results pass through
unchanged (230-260).
[FAKTA] Sell-offer block (`NFTokenAcceptOffer.cpp:263-352`):
a sell offer lacking `lsfSellNFToken` is
`tecNFTOKEN_OFFER_TYPE_MISMATCH` (265-266); own-offer
acceptance is `tecCANT_ACCEPT_OWN_NFTOKEN_OFFER`
(268-270); the seller must own the token, else
`tecNO_PERMISSION` (272-274); in direct mode the submitter
must be `sfDestination` if set (276-284). Funds: pre-
`fixNonFungibleTokensV1_2` the submitter's holdings must
cover the sell amount in all modes; under the fix only a
direct buyer is checked with `accountFunds`, and the
brokered submitter is deliberately not checked because the
buyer already covers the buy amount (286-320); failure is
`tecINSUFFICIENT_FUNDS`. For a non-native amount, under
`fixEnforceNFTokenTrustlineV2` the seller (and in direct
mode the submitter) must be trustline-authorized, and the
seller deep-frozen check runs regardless of that fix;
results pass through (322-351).
[FAKTA] Transfer-fee trustline block
(`NFTokenAcceptOffer.cpp:354-391`): it reads the buy offer
if present else the sell offer (356-363; neither is
defensive `tecINTERNAL`, 357-359). Only when the token's
transfer fee is non-zero and the amount is non-native: under
`fixEnforceNFTokenTrustline`, if the token lacks
`flagCreateTrustLines`, the minter is not the amount's
issuer, and no minter trust line exists, the result is
`tecNO_LINE` (365-374); a native amount or zero fee skips
the whole block. Under `fixEnforceNFTokenTrustlineV2` the
minter must additionally be trustline-authorized and not
deep-frozen, results unchanged (376-388). Otherwise
preclaim returns `tesSUCCESS` (391).

## A6. Apply: deletion, direct accept, brokered bridge

[FAKTA] `doApply` peeks both offers and deletes each named
offer before any payment or token transfer; a failed
deletion is `tecINTERNAL`
(`NFTokenAcceptOffer.cpp:512-540`). With both offers it
bridges inline; with one it calls `acceptOffer`; with
neither it is defensive `tecINTERNAL`
(`NFTokenAcceptOffer.cpp:542-610`).
[FAKTA] Direct accept (`acceptOffer`,
`NFTokenAcceptOffer.cpp:476-509`): seller/buyer derive
from `lsfSellNFToken` — sell offer: owner sells to the
submitter; buy offer: submitter sells to the owner
(479-482). A zero amount pays nobody and only transfers
the token (486, 507-508). Otherwise the issuer royalty is
`multiply(amount, transferFeeAsRate(fee))`, paid buyer to
issuer only when the cut is non-zero and neither seller
nor buyer is the issuer; the remainder goes buyer to
seller (488-504). Each `pay` failure returns unchanged
before the token moves.
[FAKTA] Brokered bridge (`NFTokenAcceptOffer.cpp:543-602`):
buyer is the buy-offer owner, seller the sell-offer owner,
and the starting amount is the buy amount (545-551).
Payment order is broker first, then issuer royalty
computed on what remains after the broker cut, then the
seller receives whatever is left if positive (553-598);
the comment states this ordering prevents paying out more
than the seller authorized (561-564). The broker is paid
the `sfNFTokenBrokerFee` to the submitter account when
present and non-zero (566-575). Unlike direct mode, the
brokered royalty branch has no non-zero-cut guard: when
the remainder and fee are non-zero and neither party is
the issuer, it pays the computed cut even if rounding made
it zero, then subtracts it (577-591). [ANALISIS] Worked
example at fee 10000 (10%): buy 1000, broker fee 100,
royalty 10% of 900 = 90, seller 810; the same 10% in
direct mode on 1000 is royalty 100, seller 900. If the
issuer is seller or buyer, no royalty is deducted in
either mode and the seller keeps the full remainder
(493-499, 583-590).
[FAKTA] `pay` (`NFTokenAcceptOffer.cpp:394-420`): a
negative amount is `tecINTERNAL` (400-402); payment is
`accountSend` (404). Under `fixNonFungibleTokensV1_2`, a
failed send returns unchanged, and a post-payment negative
`accountFunds` signum for either side (frozen read as
zero) is `tecINSUFFICIENT_FUNDS` (411-419); pre-fix the
`accountSend` result returns as-is (411-412).

## A7. Token transfer and buyer reserve

[FAKTA] `transferNFToken`
(`NFTokenAcceptOffer.cpp:422-474`) finds the token page
under the seller (missing is defensive `tecINTERNAL`,
428-431), removes the token (failure unchanged, 433-436),
requires the buyer account to exist (438-440), inserts the
token under the buyer (445-446), and returns the insert
result (473).
[FAKTA] Under `fixNFTokenReserve`, if insertion raised the
buyer's `sfOwnerCount`, the buyer's post-payment balance
must cover `accountReserve(ownerCountAfter)`, else
`tecINSUFFICIENT_RESERVE` (448-471); no owner-count change
or the fix disabled means no reserve check here. The
comment notes the already-deducted transaction fee makes
the requirement a few drops higher (456-460).
[ANALISIS] Because offers are deleted first (A6) and
payments precede transfer, a payment or reserve failure
surfaces after offer deletion within the same apply; the
transactor itself contains no sandbox/rollback wrapper, so
atomicity rests on the surrounding apply machinery, which
is out of scope here.

## A8. Result codes and negative cases

[FAKTA] Malformed-class (gate/preflight): `temDISABLED`
(feature gate), `temINVALID_FLAG` (non-universal flag),
`temMALFORMED` (no offer, broker fee in direct mode, or
non-positive broker fee) (A1, A3; `temMALFORMED` = -299 at
`include/xrpl/protocol/TER.h:87`, `temINVALID_FLAG` and
`temDISABLED` at `TER.h:111,114`). `temBAD_OFFER` for a
negative offer amount under its fix is returned from
preclaim despite the malformed class (A4; declared at
`TER.h:95`).
[FAKTA] Claim-class: `tecNO_LINE` (135),
`tecNO_PERMISSION` (139), `tecINSUFFICIENT_RESERVE` (141),
`tecEXPIRED` (148), `tecNFTOKEN_BUY_SELL_MISMATCH` (156),
`tecNFTOKEN_OFFER_TYPE_MISMATCH` (157),
`tecCANT_ACCEPT_OWN_NFTOKEN_OFFER` (158),
`tecINSUFFICIENT_FUNDS` (159), `tecOBJECT_NOT_FOUND`
(160), `tecINSUFFICIENT_PAYMENT` (161), plus `tecINTERNAL`
defensive paths and passthrough results from trustline
checks, `accountSend`, token removal, and insertion
(`TER.h:301,305,307,314,322-327`; A4-A7).
[ANALISIS] Negative-case summary: no offer or misplaced
broker fee, zero/missing/expired/negative offer, brokered
token/asset/destination mismatch, owner loop, sell above
buy, broker fee consuming the seller's guarantee, wrong
offer type, own-offer acceptance, non-owner seller,
destination mismatch, underfunded buyer, unauthorized or
deep-frozen trustline parties, missing issuer trust line
for a royalty, offer-deletion failure, negative or
overdrawing payment, and buyer reserve shortfall all fail
at the stages cited in A3-A7, before or during apply as
noted there.

## What this does not prove

- The harness is a synthetic branch model of the cited
  lines; it does not execute postfiatd, `accountSend`,
  `accountFunds`/`accountHolds`, trustline authorization or
  freeze internals, token page insertion/removal, offer
  deletion, or reserve arithmetic in drops, and does not
  observe a ledger.
- Amounts are plain integers; STAmount rounding in
  `multiply(amount, rate)`, transfer-fee rounding to zero,
  and IOU exponent/mantissa limits are not computed. The
  brokered zero-remainder split case is apply arithmetic
  only: preclaim rejects a broker fee greater than or
  equal to the buy amount (A4), so that state is not
  reachable through preclaim.
- Amendment enablement (`featureNonFungibleTokensV1` and
  the five fixes consulted) on any live network is not
  established; both branches are documented from source
  where the code forks on them.
- Delegation permission semantics for a delegatable
  NFTokenAcceptOffer are cited at format level only, not
  modelled.
- NFTokenMint/CreateOffer/CancelOffer/Burn, offer creation
  rules (including how negative or expired offers arise),
  and invariant checkers over NFToken state are out of
  scope.
