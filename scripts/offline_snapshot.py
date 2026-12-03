"""Fit a verified offline view into the HTML budget without touching the archive."""
import json


def plain_encode(snapshot):
    return json.dumps(snapshot, ensure_ascii=False, separators=(",", ":"))


def escaped(encoder, snapshot):
    return encoder(snapshot).replace("<", r"\u003c")


def _wallets(snapshot):
    wallets = set()
    for key in ("trades", "burns", "zeroBurns", "holders", "pools"):
        section = snapshot.get(key, {})
        for row in section.get("rows", section.get("holders", [])):
            if row.get("wallet"):
                wallets.add(row["wallet"])
    for rows in snapshot.get("compactView", {}).get("sellers", {}).values():
        wallets.update(row["wallet"] for row in rows)
    return wallets


def _preview(source, count, prune):
    result = dict(source)
    section = source.get("trades", {})
    rows = section.get("rows", [])
    if count < len(rows):
        # Keep whole timestamp groups; never claim coverage of an incomplete second.
        ordered = sorted(rows, key=lambda row: row["time"], reverse=True)
        cutoff = ordered[count - 1]["time"]
        kept = [row for row in rows if row["time"] >= cutoff]
        if len(kept) < len(rows):
            result["trades"] = {**section, "rows": kept,
                                "since": max(section["since"], cutoff)}
            if "tradeHistory" in source:
                history = source["tradeHistory"]
                result["tradeHistory"] = {**history, "complete": False,
                    "byPool": {key: {**value, "complete": False,
                        "since": max(value.get("since", cutoff), cutoff)}
                        for key, value in history.get("byPool", {}).items()}}
    if prune:
        wallets = _wallets(result)
        for key in ("identity", "domains", "fragmentNumbers"):
            part = result.get(key)
            if part and "byWallet" in part:
                result[key] = {**part, "byWallet": {wallet: record
                    for wallet, record in part["byWallet"].items() if wallet in wallets}}
    result["offlinePreview"] = {"tradeRows": len(result.get("trades", {}).get("rows", [])),
                                "fullTradeRows": len(rows), "walletMetadataLimited": prune}
    return result


def fit_snapshot(snapshot, budget, encoder=plain_encode):
    """Return (view, escaped payload); fail safely if essential data cannot fit."""
    if budget <= 0:
        raise ValueError("HTML template alone exceeds size budget")
    payload = escaped(encoder, snapshot)
    if len(payload.encode("utf-8")) <= budget:
        return snapshot, payload
    count = len(snapshot.get("trades", {}).get("rows", []))
    # Try all trades with only irrelevant offline wallet metadata removed first.
    while True:
        view = _preview(snapshot, max(1, count), True)
        payload = escaped(encoder, view)
        if len(payload.encode("utf-8")) <= budget:
            return view, payload
        if count <= 1 or "compactView" in snapshot:
            raise ValueError("Essential offline snapshot exceeds HTML budget; full archive retained")
        count = max(1, count // 2)
