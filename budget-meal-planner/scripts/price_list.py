#!/usr/bin/env python3
"""Total a shopping list across stores and find the cheapest way to buy it.

Input: a JSON file like this (prices are per item as listed, not per unit):

{
  "budget": 75.00,
  "stores": ["Aldi", "Food Lion", "Walmart"],
  "items": [
    {
      "name": "Chicken thighs, bone-in",
      "qty": "3 lb",
      "section": "Meat & seafood",
      "prices": {"Aldi": 4.47, "Food Lion": 3.87, "Walmart": 5.10},
      "sources": {"Aldi": "site 12/10", "Food Lion": "ad 12/10-12/16", "Walmart": "est."}
    },
    {
      "name": "Pasta, 16 oz",
      "qty": "1 box",
      "prices": {"Publix": 1.15, "Walmart": 1.12},
      "sources": {"Publix": "ad 12/10-12/16 BOGO"},
      "bonus_value": {"Publix": 1.15}
    },
    {"name": "Rice, 2 lb", "qty": "1 bag", "prices": {"Aldi": 1.85}}
  ]
}

- A store missing from an item's "prices" doesn't carry that item (or no price
  was found). Store totals then cover only part of the list and are flagged.
- "sources" is optional; a price with no source counts as an estimate.
- "bonus_value" is optional: the value of extra food a deal sends home that the
  plan doesn't need (a BOGO's free second item, the rest of a value pack). It
  is NOT added to what the person pays; it is reported in its own column so a
  store with a good deal doesn't just look more expensive.

Usage:
  python price_list.py list.json [--tax-rate 0.02] [--stop-cost 3] [--json]

Output: total per store, the cheapest single store that carries everything,
and the best mix of stores: each item bought wherever it's cheapest among a
set of stores, trying every combination. Each extra store must save at least
--stop-cost dollars to be worth the trip (default $3; 0 = mix whenever it's
cheaper at all; a huge number = never mix). Also reports the cheapest possible
mix ignoring that cost, and the result against the budget.
"""
import argparse
import itertools
import json
import sys


def is_estimate(item, store):
    src = (item.get("sources") or {}).get(store, "est.")
    return not src or src.strip().lower().startswith("est")


def store_totals(items, stores):
    out = []
    for s in stores:
        carried = [it for it in items if s in (it.get("prices") or {})]
        missing = [it["name"] for it in items if s not in (it.get("prices") or {})]
        total = sum(it["prices"][s] for it in carried)
        est = sum(it["prices"][s] for it in carried if is_estimate(it, s))
        bonus = sum((it.get("bonus_value") or {}).get(s, 0) for it in carried)
        out.append({
            "store": s,
            "total": round(total, 2),
            "estimated_portion": round(est, 2),
            "bonus_value": round(bonus, 2),
            "complete": not missing,
            "missing": missing,
        })
    return out


def _mixes(items, stores):
    """Every set of stores that covers the whole list, with each item at its
    cheapest store in the set. Sets where a store would buy nothing are skipped
    (a smaller set gives the same result)."""
    for r in range(1, len(stores) + 1):
        for combo in itertools.combinations(stores, r):
            total, by_store, ok = 0.0, {s: [] for s in combo}, True
            for it in items:
                p = it.get("prices") or {}
                options = [(p[s], s) for s in combo if s in p]
                if not options:
                    ok = False
                    break
                price, store = min(options)
                by_store[store].append({"name": it["name"], "price": price})
                total += price
            if ok and all(by_store.values()):
                yield combo, total, by_store


def best_mix(items, stores, stop_cost):
    """Return (recommended, cheapest): recommended charges stop_cost for each
    store beyond the first; cheapest ignores it. Ties go to fewer stores."""
    rec = cheap = None
    for combo, total, by_store in _mixes(items, stores):
        entry = {
            "stores": list(combo),
            "total": round(total, 2),
            "by_store": {s: {"items": [x["name"] for x in v],
                             "subtotal": round(sum(x["price"] for x in v), 2)}
                         for s, v in by_store.items()},
        }
        score = total + stop_cost * (len(combo) - 1)
        if rec is None or score < rec[0] - 1e-9:
            rec = (score, entry)
        if cheap is None or total < cheap[0] - 1e-9:
            cheap = (total, entry)
    return (rec[1] if rec else None), (cheap[1] if cheap else None)


def analyze(data, tax_rate=0.0, stop_cost=3.0):
    items = data.get("items") or []
    stores = data.get("stores") or sorted(
        {s for it in items for s in (it.get("prices") or {})}
    )
    budget = data.get("budget")
    totals = store_totals(items, stores)
    complete = [t for t in totals if t["complete"]]
    best_single = min(complete, key=lambda t: t["total"]) if complete else None
    mix, cheapest = best_mix(items, stores, stop_cost)
    for m in (mix, cheapest):
        if m and best_single:
            m["saves_vs_single"] = round(best_single["total"] - m["total"], 2)

    recommendation = None
    if mix:
        recommendation = {"type": "single" if len(mix["stores"]) == 1 else "mix",
                          "stores": mix["stores"], "subtotal": mix["total"]}
        tax = round(recommendation["subtotal"] * tax_rate, 2)
        recommendation["tax"] = tax
        recommendation["total"] = round(recommendation["subtotal"] + tax, 2)
        if budget is not None:
            diff = round(budget - recommendation["total"], 2)
            recommendation["budget"] = budget
            recommendation["under_budget_by" if diff >= 0 else "over_budget_by"] = abs(diff)

    return {
        "item_count": len(items),
        "store_totals": sorted(totals, key=lambda t: (not t["complete"], t["total"])),
        "best_single_store": best_single,
        "recommended_mix": mix,
        "cheapest_possible_mix": cheapest,
        "stop_cost": stop_cost,
        "tax_rate": tax_rate,
        "recommendation": recommendation,
    }


def money(x):
    return f"${x:,.2f}"


def to_markdown(r):
    show_bonus = any(t["bonus_value"] for t in r["store_totals"])
    head = "| Store | You pay | Of which estimated |"
    sep = "|---|---|---|"
    if show_bonus:
        head += " Free extras you take home |"
        sep += "---|"
    lines = [head + " Carries everything? |", sep + "---|"]
    for t in r["store_totals"]:
        carries = "yes" if t["complete"] else f"no — missing {len(t['missing'])}: " + ", ".join(t["missing"][:5])
        row = f"| {t['store']} | {money(t['total'])} | {money(t['estimated_portion'])} |"
        if show_bonus:
            row += f" {money(t['bonus_value']) if t['bonus_value'] else '—'} |"
        lines.append(row + f" {carries} |")
    lines.append("")
    rec, mix, cheap = r["recommendation"], r["recommended_mix"], r["cheapest_possible_mix"]
    if not rec:
        lines.append("**No combination of these stores carries every item.** Fill in missing prices.")
        return "\n".join(lines)
    if len(rec["stores"]) > 1:
        lines.append("**Best mix** (each item where it's cheapest):")
        for s, v in mix["by_store"].items():
            lines.append(f"- {s}: {money(v['subtotal'])} — " + ", ".join(v["items"]))
        if mix.get("saves_vs_single") is not None:
            lines.append(f"Saves {money(mix['saves_vs_single'])} vs. {r['best_single_store']['store']} alone.")
    elif cheap and len(cheap["stores"]) > 1 and cheap.get("saves_vs_single", 0) > 0:
        lines.append(f"**Mixing stores** ({' + '.join(cheap['stores'])}) would save only "
                     f"{money(cheap['saves_vs_single'])}, less than {money(r['stop_cost'])} per extra stop, so one trip.")
    else:
        lines.append("**Mixing stores:** no mix beats one store.")
    where = " + ".join(rec["stores"])
    n = len(rec["stores"])
    kind = "one trip" if n == 1 else f"{n} stops"
    lines.append(f"**Recommended:** {where} ({kind}) — subtotal {money(rec['subtotal'])}"
                 + (f", tax {money(rec['tax'])}" if rec["tax"] else ", tax not included")
                 + f", total {money(rec['total'])}")
    if "budget" in rec:
        if "under_budget_by" in rec:
            lines.append(f"**Budget {money(rec['budget'])}:** ✅ under by {money(rec['under_budget_by'])}")
        else:
            lines.append(f"**Budget {money(rec['budget'])}:** ⚠️ over by {money(rec['over_budget_by'])}")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file")
    ap.add_argument("--tax-rate", type=float, default=0.0,
                    help="grocery sales tax as a fraction, e.g. 0.02 for 2%%")
    ap.add_argument("--stop-cost", type=float, default=3.0,
                    help="savings ($) each extra store must bring to be worth the trip; 0 = mix whenever cheaper")
    ap.add_argument("--json", action="store_true", help="print JSON instead of markdown")
    args = ap.parse_args()
    try:
        with open(args.file) as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"Could not read {args.file}: {e}")
    result = analyze(data, args.tax_rate, args.stop_cost)
    print(json.dumps(result, indent=2) if args.json else to_markdown(result))


if __name__ == "__main__":
    main()
