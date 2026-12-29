"""Synthetic teaching exercise. Not a model or an independent regulatory audit.
Run with Python 3: python fairness_audit.py
Outputs are overwritten deterministically in this script's directory.
"""
from pathlib import Path
import csv
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
GROUPS = [("A", "Men", 20), ("A", "Women", 14),
          ("B", "Men", 8), ("B", "Women", 0)]
THRESHOLD = 80
FLAG_RATIO = 0.80  # elective internal investigation threshold, not a legal determination

def make_data():
    rows = []
    for race, sex, badge_count in GROUPS:
        for skill in range(50, 100):
            # Access to a nonessential badge is artificially unequal in the
            # 60-79 band where a bonus can change the decision.
            badge = int(60 <= skill < 60 + badge_count)
            baseline = skill + 20 * badge
            revised = skill
            rows.append(dict(candidate_id=f"S{len(rows)+1:03}", synthetic_race_group=race,
                synthetic_sex_group=sex, qualification_score=skill, optional_badge=badge,
                baseline_score=baseline, revised_score=revised,
                baseline_selected=int(baseline >= THRESHOLD),
                revised_selected=int(revised >= THRESHOLD)))
    return rows

def measure(rows, fields, scenario):
    clusters = defaultdict(list)
    for r in rows:
        clusters[tuple(r[f] for f in fields)].append(r)
    rates = {g: sum(x[scenario + "_selected"] for x in rs) / len(rs)
             for g, rs in clusters.items()}
    reference = max(rates.values(), default=0)
    results = []
    for group, members in sorted(clusters.items()):
        count = sum(r[scenario + "_selected"] for r in members)
        ratio = rates[group] / reference if reference else None
        results.append(dict(scenario=scenario, dimension="+".join(fields),
             group=" / ".join(group), applicants=len(members), selected=count,
             selection_rate=round(rates[group], 6),
             impact_ratio="" if ratio is None else round(ratio, 6),
             flag="undefined" if ratio is None else ("investigate" if ratio < FLAG_RATIO else "no threshold flag")))
    return results

def write_csv(name, rows):
    with (ROOT/name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def main():
    rows = make_data()
    assert len(rows) == len({r["candidate_id"] for r in rows}) == 200
    assert all(r["revised_selected"] == (r["qualification_score"] >= 80) for r in rows)
    dims = [("synthetic_race_group",), ("synthetic_sex_group",),
            ("synthetic_race_group", "synthetic_sex_group")]
    metrics = [x for scenario in ("baseline", "revised") for dim in dims
               for x in measure(rows, dim, scenario)]
    assert sum(r["baseline_selected"] for r in rows) == 122
    assert sum(r["revised_selected"] for r in rows) == 80
    assert min(r["impact_ratio"] for r in metrics if r["scenario"] == "baseline") == 0.5
    assert all(r["impact_ratio"] == 1 for r in metrics if r["scenario"] == "revised")
    assert all(sum(r["applicants"] for r in metrics if r["scenario"] == s and r["dimension"] == "+".join(d)) == 200 for s in ("baseline", "revised") for d in dims)
    assert measure([dict(synthetic_sex_group="X", baseline_selected=0)], ("synthetic_sex_group",), "baseline")[0]["impact_ratio"] == ""
    write_csv("synthetic_candidates.csv", rows)
    write_csv("fairness_results.csv", metrics)
    report = ["Synthetic screening test: PASS (assertions); this is not a fairness certification.",
              "200 fabricated records; identical qualification ranges in all four cells.",
              "Baseline selects 122/200 (61%); revised selects 80/200 (40%).",
              "Lowest intersection ratio: 0.50 baseline; 1.00 revised.",
              "The revised outcome is constructed by equal synthetic qualifications and cannot establish real-world fairness.",
              "Counts, denominators, zero-reference handling, totals and ID uniqueness checked."]
    (ROOT/"test_output.txt").write_text("\n".join(report)+"\n", encoding="utf-8")
    print("\n".join(report))

if __name__ == "__main__":
    main()
