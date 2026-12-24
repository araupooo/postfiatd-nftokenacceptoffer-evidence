#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps are anchors only: they do not
# verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "NFTokenAcceptOffer::getFlagsMask" src/xrpld/app/tx/detail/NFTokenAcceptOffer.cpp
grep -n "NFTokenAcceptOffer::preflight" src/xrpld/app/tx/detail/NFTokenAcceptOffer.cpp
grep -n "NFTokenAcceptOffer::preclaim" src/xrpld/app/tx/detail/NFTokenAcceptOffer.cpp
grep -n "NFTokenAcceptOffer::pay" src/xrpld/app/tx/detail/NFTokenAcceptOffer.cpp
grep -n "NFTokenAcceptOffer::transferNFToken" src/xrpld/app/tx/detail/NFTokenAcceptOffer.cpp
grep -n "NFTokenAcceptOffer::acceptOffer" src/xrpld/app/tx/detail/NFTokenAcceptOffer.cpp
grep -n "NFTokenAcceptOffer::doApply" src/xrpld/app/tx/detail/NFTokenAcceptOffer.cpp
grep -n "TRANSACTION(ttNFTOKEN_ACCEPT_OFFER, 29, NFTokenAcceptOffer," include/xrpl/protocol/detail/transactions.macro
grep -n "tfNFTokenAcceptOfferMask     = ~tfUniversal" include/xrpl/protocol/TxFlags.h
grep -n "LEDGER_ENTRY(ltNFTOKEN_OFFER, 0x0037, NFTokenOffer, nft_offer," include/xrpl/protocol/detail/ledger_entries.macro
grep -n "tecNFTOKEN_BUY_SELL_MISMATCH = 156" include/xrpl/protocol/TER.h
echo "UPSTREAM PIN CHECK PASS"
