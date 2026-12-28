"""Pulls one city department's purchase order lines from San Francisco's open data portal.

Source: Purchasing Commodity Data, data.sf.gov dataset ebsh-uavg (public domain, PDDL).
Writes data/orders.json: one row per purchase order, vendor names left out.
"""
import collections
import json
import urllib.parse
import urllib.request

from common import save

URL = "https://data.sfgov.org/resource/ebsh-uavg.json"
DEPT = "REC"
START, END = "2026-09-01", "2026-12-18"


def main():
    q = urllib.parse.urlencode({
        "$where": f"purchasing_department='{DEPT}' and po_dt between '{START}T00:00:00' and '{END}T23:59:59'",
        "$order": "po_dt,purchase_order,purchase_order_line", "$limit": 50000})
    req = urllib.request.Request(f"{URL}?{q}", headers={"User-Agent": "sample-before-build"})
    rows = json.load(urllib.request.urlopen(req, timeout=120))
    orders = collections.OrderedDict()
    for r in rows:
        o = orders.setdefault(r["purchase_order"], {
            "po": r["purchase_order"], "date": r["po_dt"][:10], "on_contract": bool(r.get("agreement_no")),
            "items": collections.Counter(), "amount": 0.0, "lines": 0})
        amt = float(r.get("encumbered_amount") or 0)
        o["amount"] += amt
        o["lines"] += 1
        o["items"][r.get("commodity_title") or "Not stated"] += amt
    out = []
    for o in orders.values():
        o["amount"] = round(o["amount"], 2)
        o["item"] = o["items"].most_common(1)[0][0]
        del o["items"]
        if o["amount"] > 0:
            out.append(o)
    save("orders.json", {"source": "https://data.sf.gov/d/ebsh-uavg", "department": DEPT,
                         "from": START, "to": END, "lines": len(rows), "orders": out})
    days = collections.Counter(o["date"] for o in out)
    print(len(rows), "lines,", len(out), "orders,", len(days), "days")
    print("over $20,000 off contract:", sum(o["amount"] > 20000 and not o["on_contract"] for o in out))
    print(collections.Counter(o["item"] for o in out).most_common(25))


if __name__ == "__main__":
    main()
