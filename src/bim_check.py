"""Concrete take-off and rule check for an IFC model.

    python src/bim_check.py models/Clinic_Structural.ifc
    python src/bim_check.py my_model.ifc --rules rules/concrete_rules.yaml --out output
"""
import argparse
import csv
import time
from collections import defaultdict
from pathlib import Path

from takeoff import open_model, read_elements, add_geometry
from checks import load_rules, run_rules

HERE = Path(__file__).resolve().parent.parent
MAX_ROWS_IN_REPORT = 40


def r3(x):
    return "" if x is None else round(x, 3)


def write_quantities(path, elements, tolerance):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["GlobalId", "ifc_class", "group", "name", "storey", "materials", "concrete_fraction",
                    "qto_volume_m3", "qto_field", "geom_volume_m3", "geom_closed", "diff_pct", "flag",
                    "concrete_volume_m3", "volume_from", "note"])
        for e in elements:
            if not e.is_concrete:
                continue
            vol, source = e.concrete_volume
            diff = e.volume_diff_pct
            flag = "CHECK" if diff is not None and abs(diff) > tolerance else ""
            note = "; ".join(x for x in (e.fraction_note, e.geom_note) if x)
            w.writerow([e.guid, e.ifc_class, e.group, e.name, e.storey or "(none)",
                        " | ".join(e.materials) or f"({e.property_material})",
                        round(e.concrete_fraction, 3), r3(e.qto_volume), e.qto_name, r3(e.geom_volume), e.geom_closed,
                        "" if diff is None else round(diff, 1), flag, r3(vol), source, note])


def summarise(elements):
    table = defaultdict(lambda: [0, 0.0])
    for e in elements:
        if not e.is_concrete:
            continue
        vol, _ = e.concrete_volume
        if vol is None:
            continue
        key = (e.storey or "(no storey)", e.group)
        table[key][0] += 1
        table[key][1] += vol
    return table


def write_summary(path, table):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["storey", "group", "count", "concrete_volume_m3"])
        for (storey, group), (n, vol) in sorted(table.items()):
            w.writerow([storey, group, n, round(vol, 3)])


def write_failures(path, failures):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["GlobalId", "ifc_class", "name", "storey", "rule", "value", "limit", "source"])
        for x in failures:
            w.writerow([x.guid, x.ifc_class, x.name, x.storey or "(none)", x.rule_id, x.value, x.limit, x.source])


def md_escape(s):
    return str(s).replace("|", "\\|")


def write_report(path, ifc_path, model, elements, table, failures, rules, tolerance, seconds):
    concrete = [e for e in elements if e.is_concrete]
    lines = [f"# Concrete check: {ifc_path.name}", ""]
    lines.append(f"Schema {model.schema}, {len(elements)} slabs/beams/columns/walls/footings read, "
                 f"{len(concrete)} of them concrete. Run took {seconds:.0f} s.")
    lines.append("")

    lines += ["## Concrete volume by storey (m³)", ""]
    groups = ["slabs", "beams", "columns", "walls", "footings"]
    storeys = sorted({k[0] for k in table})
    lines.append("| storey | " + " | ".join(groups) + " | total |")
    lines.append("|---" * (len(groups) + 2) + "|")
    col_totals = defaultdict(float)
    for s in storeys:
        row = []
        for g in groups:
            v = table.get((s, g), [0, 0.0])[1]
            col_totals[g] += v
            row.append(f"{v:.2f}" if v else "-")
        total = sum(table.get((s, g), [0, 0.0])[1] for g in groups)
        lines.append(f"| {md_escape(s)} | " + " | ".join(row) + f" | {total:.2f} |")
    lines.append("| **total** | " + " | ".join(f"{col_totals[g]:.2f}" for g in groups)
                 + f" | **{sum(col_totals.values()):.2f}** |")
    lines.append("")

    from_qto = sum(1 for e in concrete if e.concrete_volume[1] == "qto")
    from_geom = sum(1 for e in concrete if e.concrete_volume[1].startswith("geometry"))
    missing = [e for e in concrete if e.concrete_volume[1] == "none"]
    lines.append(f"Volumes came from the model's own numbers (Qto sets, or Revit's Volume property) for {from_qto} "
                 f"element(s) and from my own mesh volume "
                 f"for {from_geom}. {len(missing)} concrete elements have no usable volume and are left out.")
    lines.append("")

    from_prop = [e for e in concrete if not e.materials]
    if from_prop:
        v = sum(e.concrete_volume[0] or 0 for e in from_prop)
        lines.append(f"{len(from_prop)} of the concrete elements ({v:.2f} m³) have no material relationship and were "
                     "only identified from a material name written into a property set. They are in the totals "
                     "but still show up under MATERIAL-MISSING.")
        lines.append("")

    no_material = [e for e in elements if not e.materials and not e.property_material]
    if no_material:
        per_class = defaultdict(lambda: [0, 0.0])
        for e in no_material:
            v = e.qto_volume if e.qto_volume is not None else e.geom_volume
            per_class[e.ifc_class][0] += 1
            per_class[e.ifc_class][1] += v or 0
        parts = ", ".join(f"{n} {c} ({v:.2f} m³)" for c, (n, v) in sorted(per_class.items()))
        lines.append(f"Not in the table: elements with no material anywhere, which I can't call concrete or not. "
                     f"That's {parts}. Look at MATERIAL-MISSING below before trusting the total.")
        lines.append("")

    compared = [e for e in concrete if e.volume_diff_pct is not None]
    off = [e for e in compared if abs(e.volume_diff_pct) > tolerance]
    lines += ["## Quantity set vs geometry", ""]
    if not compared:
        lines.append("No element had both a quantity set volume and a mesh volume, so nothing to compare.")
    else:
        lines.append(f"{len(compared)} element(s) had both. {len(off)} differ by more than {tolerance:.0f} %.")
        if off:
            lines += ["", "| GlobalId | class | name | model m³ | from | geometry m³ | closed mesh | diff % |",
                      "|---|---|---|---|---|---|---|---|"]
            for e in sorted(off, key=lambda e: -abs(e.volume_diff_pct))[:MAX_ROWS_IN_REPORT]:
                lines.append(f"| {e.guid} | {e.ifc_class} | {md_escape(e.name)} | {e.qto_volume:.3f} | "
                             f"{md_escape(e.qto_name)} | {e.geom_volume:.3f} | {'yes' if e.geom_closed else 'no'} | "
                             f"{e.volume_diff_pct:+.1f} |")
            open_off = sum(1 for e in off if not e.geom_closed)
            if open_off:
                lines.append("")
                lines.append(f"{open_off} of these have a mesh that isn't a clean closed solid (open, or faces "
                             "wound the wrong way), so the geometry number is the wrong one there, not the model's.")
    lines.append("")

    lines += ["## Rule failures", ""]
    by_rule = defaultdict(list)
    for x in failures:
        by_rule[x.rule_id].append(x)
    lines += ["| rule | what | failures |", "|---|---|---|"]
    for rule in rules:
        lines.append(f"| {rule['id']} | {rule['description']} | {len(by_rule.get(rule['id'], []))} |")
    lines.append("")

    for rule in rules:
        hits = by_rule.get(rule["id"], [])
        if not hits:
            continue
        lines += [f"### {rule['id']}", "", "Source: " + " ".join(rule["source"].split()), ""]
        lines += ["| GlobalId | class | name | storey | value | limit |", "|---|---|---|---|---|---|"]
        for x in hits[:MAX_ROWS_IN_REPORT]:
            lines.append(f"| {x.guid} | {x.ifc_class} | {md_escape(x.name)} | {md_escape(x.storey or '-')} | "
                         f"{md_escape(x.value)} | {md_escape(x.limit)} |")
        if len(hits) > MAX_ROWS_IN_REPORT:
            lines.append(f"\n{len(hits) - MAX_ROWS_IN_REPORT} more in the failures CSV.")
        lines.append("")

    path.write_text("\n".join(lines))


def main():
    p = argparse.ArgumentParser(description="Concrete quantities and rule check for an IFC file")
    p.add_argument("ifc", type=Path)
    p.add_argument("--rules", type=Path, default=HERE / "rules" / "concrete_rules.yaml")
    p.add_argument("--out", type=Path, default=HERE / "output")
    p.add_argument("--tolerance", type=float, default=5.0,
                   help="percent difference between qto and mesh volume before it gets flagged")
    args = p.parse_args()

    start = time.time()
    model = open_model(args.ifc)
    elements = read_elements(model)
    add_geometry(model, elements)
    rules = load_rules(args.rules)
    failures = run_rules(rules, elements)
    table = summarise(elements)

    out = args.out / args.ifc.stem
    out.mkdir(parents=True, exist_ok=True)
    write_quantities(out / "quantities.csv", elements, args.tolerance)
    write_summary(out / "quantities_by_storey.csv", table)
    write_failures(out / "failures.csv", failures)
    write_report(out / "report.md", args.ifc, model, elements, table, failures, rules, args.tolerance,
                 time.time() - start)

    n_conc = sum(e.is_concrete for e in elements)
    total = sum(v[1] for v in table.values())
    print(f"{args.ifc.name}: {len(elements)} elements, {n_conc} concrete, {total:.2f} m3, "
          f"{len(failures)} rule failures -> {out}")


if __name__ == "__main__":
    main()
