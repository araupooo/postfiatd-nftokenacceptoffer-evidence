# Claim index — NFTokenAcceptOffer

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. NFTokenAcceptOffer.cpp/.h and
Transactor.h are transactor-detail files unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttNFTOKEN_ACCEPT_OFFER=29 delegatable, all fields optional (A1) | transactions.macro:394-402; tx_format_type29_delegatable_optional_fields | format | verified |
| Universal-only flags (A1) | NFTokenAcceptOffer.cpp:30-34; TxFlags.h:60-63,237-238; flags_universal_only_mask | temINVALID_FLAG | verified |
| featureNonFungibleTokensV1 off (A1) | transactions.macro:396; Transactor.h:419-420; feature_nft_v1_off_disabled | temDISABLED | verified |
| Neither offer present (A3) | NFTokenAcceptOffer.cpp:39-44; preflight_neither_offer_malformed | temMALFORMED | verified |
| Broker fee in direct mode, either side (A3) | NFTokenAcceptOffer.cpp:48-51; preflight_broker_fee_direct_mode_malformed | temMALFORMED | verified |
| Broker fee zero/negative brokered (A3) | NFTokenAcceptOffer.cpp:53-54; preflight_broker_fee_zero_or_negative_brokered_malformed | temMALFORMED | verified |
| Broker fee positive brokered (A3) | NFTokenAcceptOffer.cpp:48-57; preflight_broker_fee_positive_brokered_ok | tesSUCCESS | verified |
| Direct buy-only or sell-only (A3) | NFTokenAcceptOffer.cpp:39-57; preflight_direct_buy_or_sell_ok | tesSUCCESS | verified |
| ltNFTOKEN_OFFER fields (A2) | ledger_entries.macro:45-55; lt_nftoken_offer_fields | object | verified |
| Buy offer zero ID (A4) | NFTokenAcceptOffer.cpp:67-68; preclaim_buy_offer_zero_id_not_found | tecOBJECT_NOT_FOUND | verified |
| Sell offer missing (A4) | NFTokenAcceptOffer.cpp:70-73; preclaim_sell_offer_missing_not_found | tecOBJECT_NOT_FOUND | verified |
| Expired offer (A4) | NFTokenAcceptOffer.cpp:75-76; preclaim_expired_offer | tecEXPIRED | verified |
| Negative amount, fix on (A4) | NFTokenAcceptOffer.cpp:80-82; preclaim_negative_amount_fix_on_bad_offer | temBAD_OFFER | verified |
| Negative amount, fix off passes loader (A4) | NFTokenAcceptOffer.cpp:80-84; preclaim_negative_amount_fix_off_passes_check_offer | tesSUCCESS | verified |
| Brokered token mismatch (A4) | NFTokenAcceptOffer.cpp:100-101; brokered_token_mismatch | tecNFTOKEN_BUY_SELL_MISMATCH | verified |
| Brokered asset mismatch (A4) | NFTokenAcceptOffer.cpp:104-105; brokered_asset_mismatch | tecNFTOKEN_BUY_SELL_MISMATCH | verified |
| Brokered owner loop, V1_2 on (A4) | NFTokenAcceptOffer.cpp:109-111; brokered_loop_same_owner_v12_cant_accept_own | tecCANT_ACCEPT_OWN_NFTOKEN_OFFER | verified |
| Brokered owner loop, pre-V1_2 (A4) | NFTokenAcceptOffer.cpp:109-111; brokered_loop_same_owner_pre_v12_passes | tesSUCCESS | verified |
| Brokered sell above buy (A4) | NFTokenAcceptOffer.cpp:115-116; brokered_sell_gt_buy_insufficient_payment | tecINSUFFICIENT_PAYMENT | verified |
| Brokered sell equals buy (A4) | NFTokenAcceptOffer.cpp:115-116; brokered_sell_eq_buy_ok | tesSUCCESS | verified |
| Brokered buy destination not submitter, V1_2 (A4) | NFTokenAcceptOffer.cpp:123-126; brokered_buy_destination_v12_not_submitter_no_permission | tecNO_PERMISSION | verified |
| Brokered destinations counterparty, pre-V1_2 (A4) | NFTokenAcceptOffer.cpp:128-143; brokered_destination_pre_v12_counterparty_ok | tesSUCCESS | verified |
| Brokered sell destination stranger, pre-V1_2 (A4) | NFTokenAcceptOffer.cpp:142-143; brokered_sell_destination_pre_v12_mismatch | tecNFTOKEN_BUY_SELL_MISMATCH | verified |
| Broker fee issue mismatch (A4) | NFTokenAcceptOffer.cpp:152-153; brokered_broker_fee_issue_mismatch | tecNFTOKEN_BUY_SELL_MISMATCH | verified |
| Broker fee equals buy amount (A4) | NFTokenAcceptOffer.cpp:155-156; brokered_broker_fee_ge_buy_insufficient_payment | tecINSUFFICIENT_PAYMENT | verified |
| Broker fee leaves seller short (A4) | NFTokenAcceptOffer.cpp:158-159; brokered_broker_fee_leaves_seller_short | tecINSUFFICIENT_PAYMENT | verified |
| Broker fee exact spread (A4) | NFTokenAcceptOffer.cpp:155-159; brokered_broker_fee_exact_spread_ok | tesSUCCESS | verified |
| Broker fee trustline passthrough (A4) | NFTokenAcceptOffer.cpp:161-180; brokered_broker_fee_trustline_passthrough | passthrough | verified |
| Buy offer carries sell flag (A5) | NFTokenAcceptOffer.cpp:186-187; direct_buy_offer_is_sell_type_mismatch | tecNFTOKEN_OFFER_TYPE_MISMATCH | verified |
| Sell offer lacks sell flag (A5) | NFTokenAcceptOffer.cpp:265-266; direct_sell_offer_not_sell_type_mismatch | tecNFTOKEN_OFFER_TYPE_MISMATCH | verified |
| Own offer, either side (A5) | NFTokenAcceptOffer.cpp:190-191,269-270; direct_own_offer_cant_accept | tecCANT_ACCEPT_OWN_NFTOKEN_OFFER | verified |
| Direct buy acceptor not token owner (A5) | NFTokenAcceptOffer.cpp:194-196; direct_buy_acceptor_not_owner_no_permission | tecNO_PERMISSION | verified |
| Direct sell seller not token owner (A5) | NFTokenAcceptOffer.cpp:273-274; direct_sell_seller_not_owner_no_permission | tecNO_PERMISSION | verified |
| Direct destination mismatch, either side (A5) | NFTokenAcceptOffer.cpp:203-205,281-283; direct_destination_mismatch_no_permission | tecNO_PERMISSION | verified |
| Direct buy buyer underfunded (A5) | NFTokenAcceptOffer.cpp:212-228; direct_buy_buyer_insufficient_funds | tecINSUFFICIENT_FUNDS | verified |
| Direct sell acceptor underfunded (A5) | NFTokenAcceptOffer.cpp:299-319; direct_sell_acceptor_insufficient_funds | tecINSUFFICIENT_FUNDS | verified |
| Brokered submitter funds unchecked, V1_2 (A5) | NFTokenAcceptOffer.cpp:299-320; brokered_submitter_funds_not_checked_v12 | tesSUCCESS | verified |
| Trustline authorized passthrough, buy/sell owner (A5) | NFTokenAcceptOffer.cpp:237-240,327-333; trustline_authorized_passthrough | passthrough | verified |
| Seller deep-frozen ungated by trustline V2 (A5) | NFTokenAcceptOffer.cpp:347-350; deep_frozen_seller_passthrough_ungated | passthrough | verified |
| Royalty, no issuer trust line (A5) | NFTokenAcceptOffer.cpp:365-374; transfer_fee_no_issuer_line_no_line | tecNO_LINE | verified |
| Royalty, native amount skips line check (A5) | NFTokenAcceptOffer.cpp:365; transfer_fee_native_amount_skips_line_check | tesSUCCESS | verified |
| Direct royalty split 1000 at 10% (A6) | NFTokenAcceptOffer.cpp:488-504; apply_direct_sell_royalty_split | 100/900 | verified |
| Issuer is party: no cut; zero amount pays nobody (A6) | NFTokenAcceptOffer.cpp:486-504; apply_direct_issuer_is_party_no_cut | no cut | verified |
| Brokered order: broker, royalty on remainder, seller (A6) | NFTokenAcceptOffer.cpp:566-598; apply_brokered_broker_then_royalty_on_remainder | 100/90/810 | verified |
| Brokered no fee; zero remainder arithmetic (A6) | NFTokenAcceptOffer.cpp:566-598; apply_brokered_no_fee_seller_gets_remainder | remainder | verified |
| pay negative/postcheck/pre-fix passthrough (A6) | NFTokenAcceptOffer.cpp:400-419; pay_negative_internal_and_postcheck | codes | verified |
| Buyer reserve under fixNFTokenReserve (A7) | NFTokenAcceptOffer.cpp:454-471; transfer_reserve_fix | tecINSUFFICIENT_RESERVE | verified |
| Offer deletion failure / neither offer (A6) | NFTokenAcceptOffer.cpp:524-540,610; doapply_delete_offer_failure_internal | tecINTERNAL | verified |
