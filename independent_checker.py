#!/usr/bin/env python3
"""
ref_cashflow.py — INDEPENDENT reference implementation of the 13-week forecast.

Deliberately uses a DIFFERENT algorithm from the shipped JS:
  - the JS generates a sequence of occurrences per item (step/add-months walk)
  - this file walks every calendar day in a wide range and asks
    "does this item occur on this exact day?" as a pure predicate.

If the two disagree anywhere, one of them is wrong. That is the point.

Reads the state JSON, writes expected.json.
"""
import json, sys, calendar
from datetime import date, timedelta

KINDS = ("once", "weekly", "biweekly", "monthly", "quarterly")


def parse_date(s):
    y, m, d = (int(x) for x in s.split("-"))
    # strict: raises ValueError on Sep 31 etc. The browser silently rolls over.
    return date(y, m, d)


def months_between(a, b):
    return (b.year - a.year) * 12 + (b.month - a.month)


def occurs_on(item, day):
    """Pure predicate: does this item land on `day`?"""
    anchor = parse_date(item["date"])
    if day < anchor:
        return False
    kind = item["kind"]
    if kind == "once":
        return day == anchor
    if kind in ("weekly", "biweekly"):
        step = 7 if kind == "weekly" else 14
        return (day - anchor).days % step == 0
    if kind in ("monthly", "quarterly"):
        step = 1 if kind == "monthly" else 3
        mb = months_between(anchor, day)
        if mb % step != 0:
            return False
        last = calendar.monthrange(day.year, day.month)[1]
        return day.day == min(anchor.day, last)
    raise ValueError("unknown kind: " + kind)


def monday_of(d):
    return d - timedelta(days=d.weekday())


def r2(x):
    return round(x + 0.0, 2)


def forecast(state):
    as_of = parse_date(state["asOf"])
    start = monday_of(as_of)
    end = start + timedelta(days=13 * 7 - 1)
    late = int(state.get("scenario", {}).get("lateDays", 0) or 0)
    drop = float(state.get("scenario", {}).get("salesDrop", 0) or 0)

    weeks = []
    for i in range(13):
        s = start + timedelta(days=i * 7)
        weeks.append({
            "idx": i + 1,
            "start": s.isoformat(),
            "end": (s + timedelta(days=6)).isoformat(),
            "friday": (s + timedelta(days=4)).isoformat(),
            "inflow": 0.0, "outflow": 0.0, "hits": [],
        })

    pushed_out = 0.0
    pushed_count = 0

    # Wide scan: 400 days either side so nothing can be missed by a window trick.
    scan_lo = start - timedelta(days=400)
    scan_hi = end + timedelta(days=400)

    for item in state["items"]:
        if item["kind"] not in KINDS:
            raise ValueError("bad kind " + item["kind"])
        day = scan_lo
        while day <= scan_hi:
            if occurs_on(item, day):
                due = day
                when = due + timedelta(days=late) if item["dir"] == "in" else due
                amt = float(item["amount"])
                if item["dir"] == "in":
                    conf = item.get("confidence")
                    conf = 100.0 if conf is None else float(conf)
                    amt = amt * (conf / 100.0) * (1.0 - drop / 100.0)
                if start <= when <= end:
                    wi = (when - start).days // 7
                    w = weeks[wi]
                    if item["dir"] == "in":
                        w["inflow"] += amt
                    else:
                        w["outflow"] += amt
                    w["hits"].append({"name": item["name"], "dir": item["dir"],
                                      "amount": r2(amt), "date": when.isoformat()})
                elif when > end and start <= due <= end:
                    # Was due inside the quarter; the delay pushed it out of it.
                    pushed_out += amt
                    pushed_count += 1
            day += timedelta(days=1)

    bal = float(state["openingBalance"])
    cushion_amt = float(state["buffer"])
    tot_in = tot_out = 0.0
    lowest = danger = cushion = None
    for w in weeks:
        w["inflow"] = r2(w["inflow"])
        w["outflow"] = r2(w["outflow"])
        w["net"] = r2(w["inflow"] - w["outflow"])
        bal = r2(bal + w["net"])
        w["closing"] = bal
        tot_in += w["inflow"]
        tot_out += w["outflow"]
        if lowest is None or w["closing"] < lowest["closing"]:
            lowest = w
        if danger is None and w["closing"] < 0:
            danger = w
        if cushion is None and w["closing"] < cushion_amt:
            cushion = w

    return {
        "weeks": weeks,
        "opening": float(state["openingBalance"]),
        "totalIn": r2(tot_in),
        "totalOut": r2(tot_out),
        "netChange": r2(tot_in - tot_out),
        "ending": weeks[12]["closing"],
        "lowestIdx": lowest["idx"], "lowestClosing": lowest["closing"],
        "dangerIdx": danger["idx"] if danger else None,
        "dangerClosing": danger["closing"] if danger else None,
        "cushionIdx": cushion["idx"] if cushion else None,
        "cushionAmt": cushion_amt,
        "windowStart": start.isoformat(), "windowEnd": end.isoformat(),
        "pushedOut": r2(pushed_out), "pushedOutCount": pushed_count,
    }


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "state.json"
    out = sys.argv[2] if len(sys.argv) > 2 else "expected.json"
    state = json.load(open(src))
    scenarios = state.pop("_scenarios", [{"lateDays": 0, "salesDrop": 0}])
    results = {}
    for sc in scenarios:
        st = json.loads(json.dumps(state))
        st["scenario"] = {"lateDays": sc.get("lateDays", 0), "salesDrop": sc.get("salesDrop", 0)}
        if "buffer" in sc:
            st["buffer"] = sc["buffer"]
        key = "late%s_drop%s_buf%s" % (st["scenario"]["lateDays"],
                                       st["scenario"]["salesDrop"], st["buffer"])
        results[key] = forecast(st)
    json.dump(results, open(out, "w"), indent=2)
    print("wrote", out, "with", len(results), "scenario(s)")
