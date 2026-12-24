#!/usr/bin/env python3
"""Synthetic offline model of NFTokenAcceptOffer branches at pinned
postfiatd 0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute
postfiatd and does not observe a ledger. Amounts are plain numbers;
transfer-fee cut = amount * fee / 100000 (fee 50000 = 50%)."""
import hashlib, json, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
TX_TYPE = 29  # transactions.macro:394-402
LT_NFTOKEN_OFFER = 0x0037  # ledger_entries.macro:45-55
OFFER_FIELDS = ("sfOwner", "sfNFTokenID", "sfAmount", "sfOwnerNode",
                "sfNFTokenOfferNode", "sfDestination", "sfExpiration",
                "sfPreviousTxnID", "sfPreviousTxnLgrSeq")
TF_UNIVERSAL = 0xC0000000  # TxFlags.h:60-63
LSF_SELL_NFTOKEN = 0x00000001  # LedgerFormats.h:180

def preflight(feature=True, flags=0, bo=True, so=False, broker_fee=None):
    # Gate: Transactor.h:419-428; mask TxFlags.h:238 via cpp:30-34;
    # then NFTokenAcceptOffer::preflight cpp:37-58.
    if not feature:
        return "temDISABLED"
    if flags & ~TF_UNIVERSAL:
        return "temINVALID_FLAG"
    if not bo and not so:  # cpp:42-44
        return "temMALFORMED"
    if broker_fee is not None:  # cpp:48-55
        if not bo or not so:
            return "temMALFORMED"
        if broker_fee <= 0:
            return "temMALFORMED"
    return "tesSUCCESS"

def offer(owner="seller", token="tok1", amount=100, issue="XRP",
          sell=True, destination=None, expired=False, exists=True,
          id_zero=False):
    return dict(owner=owner, token=token, amount=amount, issue=issue,
                sell=sell, destination=destination, expired=expired,
                exists=exists, id_zero=id_zero)

def check_offer(o, fix_neg=True):
    # cpp:63-87
    if o is None:
        return "tesSUCCESS"
    if o["id_zero"] or not o["exists"]:
        return "tecOBJECT_NOT_FOUND"
    if o["expired"]:
        return "tecEXPIRED"
    if o["amount"] < 0 and fix_neg:
        return "temBAD_OFFER"
    return "tesSUCCESS"

def preclaim(account="acceptor", bo=None, so=None, broker_fee=None,
             broker_fee_issue=None, fix_neg=True, v12=True,
             trust_v2=True, trust_v1=True,
             acceptor_owns=True, seller_owns=True,
             buyer_funds=1000, buyer_holds=1000,
             account_funds=1000, account_holds=1000,
             bo_owner_auth="tesSUCCESS", acceptor_auth="tesSUCCESS",
             acceptor_frozen="tesSUCCESS", so_owner_auth="tesSUCCESS",
             so_owner_frozen="tesSUCCESS", broker_auth="tesSUCCESS",
             broker_frozen="tesSUCCESS", transfer_fee=0,
             issuer="issuer", create_trustlines=False,
             issuer_line=True, issuer_auth="tesSUCCESS",
             issuer_frozen="tesSUCCESS"):
    # NFTokenAcceptOffer::preclaim cpp:61-392, checks in source order.
    err = check_offer(bo, fix_neg)  # cpp:89-94, buy checked first
    if err != "tesSUCCESS":
        return err
    err = check_offer(so, fix_neg)
    if err != "tesSUCCESS":
        return err
    if bo and so:  # brokered, cpp:96-182
        if bo["token"] != so["token"]:  # 100-101
            return "tecNFTOKEN_BUY_SELL_MISMATCH"
        if bo["issue"] != so["issue"]:  # 104-105
            return "tecNFTOKEN_BUY_SELL_MISMATCH"
        if v12 and bo["owner"] == so["owner"]:  # 109-111
            return "tecCANT_ACCEPT_OWN_NFTOKEN_OFFER"
        if so["amount"] > bo["amount"]:  # 115-116
            return "tecINSUFFICIENT_PAYMENT"
        for o, other in ((bo, so), (so, bo)):  # destinations 118-144
            dest = o["destination"]
            if dest is not None:
                if v12:
                    if dest != account:
                        return "tecNO_PERMISSION"
                elif dest != other["owner"] and dest != account:
                    return "tecNFTOKEN_BUY_SELL_MISMATCH"
        if broker_fee is not None:  # 150-181
            if (broker_fee_issue or bo["issue"]) != bo["issue"]:
                return "tecNFTOKEN_BUY_SELL_MISMATCH"
            if broker_fee >= bo["amount"]:
                return "tecINSUFFICIENT_PAYMENT"
            if so["amount"] > bo["amount"] - broker_fee:
                return "tecINSUFFICIENT_PAYMENT"
            if broker_fee_issue not in (None, "XRP") and trust_v2:
                if broker_auth != "tesSUCCESS":
                    return broker_auth
                if broker_frozen != "tesSUCCESS":
                    return broker_frozen
    if bo:  # cpp:184-261
        if bo["sell"]:  # 186-187: buy offer must not carry sell flag
            return "tecNFTOKEN_OFFER_TYPE_MISMATCH"
        if bo["owner"] == account:  # 190-191
            return "tecCANT_ACCEPT_OWN_NFTOKEN_OFFER"
        if not so and not acceptor_owns:  # 194-196
            return "tecNO_PERMISSION"
        if not so and bo["destination"] not in (None, account):  # 199-206
            return "tecNO_PERMISSION"
        needed = bo["amount"]  # funds 212-228
        if (buyer_funds if v12 else buyer_holds) < needed:
            return "tecINSUFFICIENT_FUNDS"
        if trust_v2 and bo["issue"] != "XRP":  # 234-260
            if bo_owner_auth != "tesSUCCESS":
                return bo_owner_auth
            if not so:
                if acceptor_auth != "tesSUCCESS":
                    return acceptor_auth
                if acceptor_frozen != "tesSUCCESS":
                    return acceptor_frozen
    if so:  # cpp:263-352
        if not so["sell"]:  # 265-266
            return "tecNFTOKEN_OFFER_TYPE_MISMATCH"
        if so["owner"] == account:  # 269-270
            return "tecCANT_ACCEPT_OWN_NFTOKEN_OFFER"
        if not seller_owns:  # 273-274
            return "tecNO_PERMISSION"
        if not bo and so["destination"] not in (None, account):  # 277-284
            return "tecNO_PERMISSION"
        needed = so["amount"]  # funds 287-320; brokered+v12: no submitter check
        if not v12:
            if account_holds < needed:
                return "tecINSUFFICIENT_FUNDS"
        elif not bo:
            if account_funds < needed:
                return "tecINSUFFICIENT_FUNDS"
        if so["issue"] != "XRP":  # 323-351
            if trust_v2:
                if so_owner_auth != "tesSUCCESS":
                    return so_owner_auth
                if not bo and acceptor_auth != "tesSUCCESS":
                    return acceptor_auth
            if so_owner_frozen != "tesSUCCESS":  # deep-frozen, ungated
                return so_owner_frozen
    o = bo or so  # transfer-fee trustline block cpp:354-391
    if o is None:
        return "tecINTERNAL"
    if transfer_fee != 0 and o["issue"] != "XRP":
        if (trust_v1 and not create_trustlines
                and issuer != o["issue"].split(":")[-1]
                and not issuer_line):  # 370-374
            return "tecNO_LINE"
        if trust_v2:  # 377-388
            if issuer_auth != "tesSUCCESS":
                return issuer_auth
            if issuer_frozen != "tesSUCCESS":
                return issuer_frozen
    return "tesSUCCESS"

def pay(amount, send="tesSUCCESS", v12=True, from_sign=1, to_sign=1):
    # cpp:395-420
    if amount < 0:
        return "tecINTERNAL"
    if not v12:
        return send
    if send != "tesSUCCESS":
        return send
    if from_sign < 0 or to_sign < 0:
        return "tecINSUFFICIENT_FUNDS"
    return "tesSUCCESS"

def direct_split(amount, fee, seller, buyer, issuer):
    # acceptOffer cpp:486-505. Returns [(to, amount), ...] in pay order.
    if amount == 0:
        return []
    payments, rest = [], amount
    if fee != 0:
        cut = amount * fee // 100000  # Rate.h:96-98; Rate2.cpp:45-48
        if cut != 0 and seller != issuer and buyer != issuer:
            payments.append((issuer, cut)); rest -= cut
    payments.append((seller, rest))
    return payments

def brokered_split(buy_amount, broker_fee, fee, seller, buyer, issuer,
                   broker="broker"):
    # doApply brokered cpp:551-598: broker, then royalty on remainder,
    # then seller. Note: no cut!=0 guard here (cpp:583-590).
    payments, amount = [], buy_amount
    if broker_fee:
        payments.append((broker, broker_fee)); amount -= broker_fee
    if amount != 0 and fee != 0:
        cut = amount * fee // 100000
        if seller != issuer and buyer != issuer:
            payments.append((issuer, cut)); amount -= cut
    if amount > 0:
        payments.append((seller, amount))
    return payments

def transfer(before=1, after=2, balance=100, reserve=50,
             fix_reserve=True, insert="tesSUCCESS", found=True,
             remove="tesSUCCESS", buyer_exists=True):
    # transferNFToken cpp:423-474
    if not found:
        return "tecINTERNAL"
    if remove != "tesSUCCESS":
        return remove
    if not buyer_exists:
        return "tecINTERNAL"
    if fix_reserve and after > before and balance < reserve:
        return "tecINSUFFICIENT_RESERVE"
    return insert

def doapply_delete(bo=True, so=True, delete_bo=True, delete_so=True):
    # doApply cpp:521-610: offers deleted before any payment/transfer.
    if bo and not delete_bo:
        return "tecINTERNAL"
    if so and not delete_so:
        return "tecINTERNAL"
    if not bo and not so:
        return "tecINTERNAL"
    return "tesSUCCESS"

def B(**kw):
    return offer(**{"owner": "buyer", "sell": False, **kw})  # buy offer
def S(**kw):
    return offer(**{"owner": "seller", "sell": True, **kw})  # sell offer

CASES = []
def case(name, got, want):
    CASES.append((name, got, want))

case("tx_format_type29_delegatable_optional_fields",
     (TX_TYPE, "delegatable", "featureNonFungibleTokensV1"),
     (29, "delegatable", "featureNonFungibleTokensV1"))
case("flags_universal_only_mask",
     (preflight(flags=0x00000001), preflight(flags=TF_UNIVERSAL)),
     ("temINVALID_FLAG", "tesSUCCESS"))
case("feature_nft_v1_off_disabled", preflight(feature=False), "temDISABLED")
case("preflight_neither_offer_malformed",
     preflight(bo=False, so=False), "temMALFORMED")
case("preflight_broker_fee_direct_mode_malformed",
     (preflight(bo=True, so=False, broker_fee=1),
      preflight(bo=False, so=True, broker_fee=1)),
     ("temMALFORMED", "temMALFORMED"))
case("preflight_broker_fee_zero_or_negative_brokered_malformed",
     (preflight(bo=True, so=True, broker_fee=0),
      preflight(bo=True, so=True, broker_fee=-5)),
     ("temMALFORMED", "temMALFORMED"))
case("preflight_broker_fee_positive_brokered_ok",
     preflight(bo=True, so=True, broker_fee=1), "tesSUCCESS")
case("preflight_direct_buy_or_sell_ok",
     (preflight(bo=True), preflight(bo=False, so=True)),
     ("tesSUCCESS", "tesSUCCESS"))
case("lt_nftoken_offer_fields", (LT_NFTOKEN_OFFER, len(OFFER_FIELDS)),
     (0x0037, 9))
case("preclaim_buy_offer_zero_id_not_found",
     preclaim(bo=B(id_zero=True)), "tecOBJECT_NOT_FOUND")
case("preclaim_sell_offer_missing_not_found",
     preclaim(so=S(exists=False)), "tecOBJECT_NOT_FOUND")
case("preclaim_expired_offer", preclaim(so=S(expired=True)), "tecEXPIRED")
case("preclaim_negative_amount_fix_on_bad_offer",
     preclaim(so=S(amount=-1)), "temBAD_OFFER")
case("preclaim_negative_amount_fix_off_passes_check_offer",
     check_offer(S(amount=-1), fix_neg=False), "tesSUCCESS")
case("brokered_token_mismatch",
     preclaim(account="broker", bo=B(token="a"), so=S(token="b")),
     "tecNFTOKEN_BUY_SELL_MISMATCH")
case("brokered_asset_mismatch",
     preclaim(account="broker", bo=B(issue="USD:iss"), so=S(issue="EUR:iss")),
     "tecNFTOKEN_BUY_SELL_MISMATCH")
case("brokered_loop_same_owner_v12_cant_accept_own",
     preclaim(account="broker", bo=B(owner="x"), so=S(owner="x")),
     "tecCANT_ACCEPT_OWN_NFTOKEN_OFFER")
case("brokered_loop_same_owner_pre_v12_passes",
     preclaim(account="broker", bo=B(owner="x"), so=S(owner="x"), v12=False),
     "tesSUCCESS")
case("brokered_sell_gt_buy_insufficient_payment",
     preclaim(account="broker", bo=B(amount=90), so=S(amount=100)),
     "tecINSUFFICIENT_PAYMENT")
case("brokered_sell_eq_buy_ok",
     preclaim(account="broker", bo=B(amount=100), so=S(amount=100)),
     "tesSUCCESS")
case("brokered_buy_destination_v12_not_submitter_no_permission",
     preclaim(account="broker", bo=B(destination="seller"), so=S()),
     "tecNO_PERMISSION")
case("brokered_destination_pre_v12_counterparty_ok",
     preclaim(account="broker", bo=B(destination="seller"),
              so=S(destination="buyer"), v12=False), "tesSUCCESS")
case("brokered_sell_destination_pre_v12_mismatch",
     preclaim(account="broker", bo=B(), so=S(destination="stranger"),
              v12=False), "tecNFTOKEN_BUY_SELL_MISMATCH")
case("brokered_broker_fee_issue_mismatch",
     preclaim(account="broker", bo=B(amount=200), so=S(amount=100),
              broker_fee=10, broker_fee_issue="EUR:iss"),
     "tecNFTOKEN_BUY_SELL_MISMATCH")
case("brokered_broker_fee_ge_buy_insufficient_payment",
     preclaim(account="broker", bo=B(amount=100), so=S(amount=50),
              broker_fee=100), "tecINSUFFICIENT_PAYMENT")
case("brokered_broker_fee_leaves_seller_short",
     preclaim(account="broker", bo=B(amount=100), so=S(amount=95),
              broker_fee=10), "tecINSUFFICIENT_PAYMENT")
case("brokered_broker_fee_exact_spread_ok",
     preclaim(account="broker", bo=B(amount=100), so=S(amount=90),
              broker_fee=10), "tesSUCCESS")
case("brokered_broker_fee_trustline_passthrough",
     preclaim(account="broker", bo=B(amount=200, issue="USD:iss"),
              so=S(amount=100, issue="USD:iss"), broker_fee=10,
              broker_fee_issue="USD:iss", broker_auth="tecNO_AUTH"),
     "tecNO_AUTH")
case("direct_buy_offer_is_sell_type_mismatch",
     preclaim(bo=offer(owner="buyer", sell=True)),
     "tecNFTOKEN_OFFER_TYPE_MISMATCH")
case("direct_sell_offer_not_sell_type_mismatch",
     preclaim(so=offer(owner="seller", sell=False)),
     "tecNFTOKEN_OFFER_TYPE_MISMATCH")
case("direct_own_offer_cant_accept",
     (preclaim(account="buyer", bo=B()),
      preclaim(account="seller", so=S())),
     ("tecCANT_ACCEPT_OWN_NFTOKEN_OFFER",) * 2)
case("direct_buy_acceptor_not_owner_no_permission",
     preclaim(bo=B(), acceptor_owns=False), "tecNO_PERMISSION")
case("direct_sell_seller_not_owner_no_permission",
     preclaim(so=S(), seller_owns=False), "tecNO_PERMISSION")
case("direct_destination_mismatch_no_permission",
     (preclaim(bo=B(destination="other")),
      preclaim(so=S(destination="other"))),
     ("tecNO_PERMISSION", "tecNO_PERMISSION"))
case("direct_buy_buyer_insufficient_funds",
     preclaim(bo=B(amount=100), buyer_funds=99), "tecINSUFFICIENT_FUNDS")
case("direct_sell_acceptor_insufficient_funds",
     preclaim(so=S(amount=100), account_funds=99), "tecINSUFFICIENT_FUNDS")
case("brokered_submitter_funds_not_checked_v12",
     preclaim(account="broker", bo=B(amount=100), so=S(amount=90),
              account_funds=0, account_holds=0), "tesSUCCESS")
case("trustline_authorized_passthrough",
     (preclaim(bo=B(issue="USD:iss"), bo_owner_auth="tecNO_AUTH"),
      preclaim(so=S(issue="USD:iss"), so_owner_auth="tecNO_AUTH")),
     ("tecNO_AUTH", "tecNO_AUTH"))
case("deep_frozen_seller_passthrough_ungated",
     preclaim(so=S(issue="USD:iss"), trust_v2=False,
              so_owner_frozen="tecFROZEN"), "tecFROZEN")
case("transfer_fee_no_issuer_line_no_line",
     preclaim(so=S(issue="USD:iss"), transfer_fee=1000,
              issuer_line=False), "tecNO_LINE")
case("transfer_fee_native_amount_skips_line_check",
     preclaim(so=S(issue="XRP"), transfer_fee=1000, issuer_line=False),
     "tesSUCCESS")
case("apply_direct_sell_royalty_split",
     direct_split(1000, 10000, "seller", "buyer", "issuer"),
     [("issuer", 100), ("seller", 900)])
case("apply_direct_issuer_is_party_no_cut",
     (direct_split(1000, 10000, "issuer", "buyer", "issuer"),
      direct_split(1000, 10000, "seller", "issuer", "issuer"),
      direct_split(0, 10000, "seller", "buyer", "issuer")),
     ([("issuer", 1000)], [("seller", 1000)], []))
case("apply_brokered_broker_then_royalty_on_remainder",
     brokered_split(1000, 100, 10000, "seller", "buyer", "issuer"),
     [("broker", 100), ("issuer", 90), ("seller", 810)])
case("apply_brokered_no_fee_seller_gets_remainder",
     (brokered_split(1000, 0, 0, "seller", "buyer", "issuer"),
      brokered_split(100, 100, 10000, "seller", "buyer", "issuer")),
     ([("seller", 1000)], [("broker", 100)]))
case("pay_negative_internal_and_postcheck",
     (pay(-1), pay(10, from_sign=-1), pay(10, v12=False, from_sign=-1),
      pay(10, send="tecPATH_DRY")),
     ("tecINTERNAL", "tecINSUFFICIENT_FUNDS", "tesSUCCESS", "tecPATH_DRY"))
case("transfer_reserve_fix",
     (transfer(balance=49, reserve=50),
      transfer(balance=49, reserve=50, fix_reserve=False),
      transfer(before=2, after=2, balance=0, reserve=50)),
     ("tecINSUFFICIENT_RESERVE", "tesSUCCESS", "tesSUCCESS"))
case("doapply_delete_offer_failure_internal",
     (doapply_delete(delete_bo=False), doapply_delete(delete_so=False),
      doapply_delete(bo=False, so=False)),
     ("tecINTERNAL",) * 3)

def main():
    results = [{"case": n, "detail": "ok" if g == w else
                f"got {g!r} want {w!r}", "pass": g == w}
               for n, g, w in CASES]
    passed = sum(r["pass"] for r in results)
    digest = hashlib.sha256(json.dumps(
        results, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    out = {"pin": PIN, "passed": passed, "total": len(results),
           "overall_pass": passed == len(results), "digest": digest,
           "cases": results}
    json.dump(out, sys.stdout, indent=2, sort_keys=True)
    print()
    print(f"HARNESS {'PASS' if out['overall_pass'] else 'FAIL'}: "
          f"{passed}/{len(results)} cases passed", file=sys.stderr)
    print(f"digest: {digest}", file=sys.stderr)
    return 0 if out["overall_pass"] else 1

if __name__ == "__main__":
    sys.exit(main())
