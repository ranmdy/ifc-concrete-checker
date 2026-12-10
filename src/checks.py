from dataclasses import dataclass

import yaml


@dataclass
class Failure:
    guid: str
    ifc_class: str
    name: str
    storey: str
    rule_id: str
    description: str
    value: str
    limit: str
    source: str


def load_rules(path):
    with open(path) as f:
        return yaml.safe_load(f)["rules"]


def applies(rule, el):
    if not any(el.ifc_class == c or (c == "IfcWall" and el.ifc_class == "IfcWallStandardCase") for c in rule["applies_to"]):
        return False
    if not rule.get("all_elements") and not el.is_concrete:
        return False
    if el.predefined_type.upper() in rule.get("skip_predefined_types", []):
        return False
    if rule.get("only_if_load_bearing") and el.load_bearing is not True:
        return False
    skip = rule.get("skip_if_material_contains")
    if skip and any(skip.lower() in m.lower() for m in el.materials):
        return False
    return True


def fmt(x):
    return f"{x:.0f}" if x is not None else ""


def check_one(rule, el):
    """Returns (value, limit) on failure, None on pass. Unmeasurable -> no verdict."""
    check = rule["check"]

    if check == "min_cross_section":
        if el.min_section_mm is None:
            return None
        if el.min_section_mm < rule["limit_mm"]:
            return f"{fmt(el.min_section_mm)} mm (geometry bbox)", f">= {rule['limit_mm']} mm"

    elif check == "min_thickness":
        if el.thickness_mm is None:
            return None
        # 1 mm slack so a 99.99 mm export of a 100 mm wall doesn't fail
        if el.thickness_mm < rule["limit_mm"] - 1:
            return f"{fmt(el.thickness_mm)} mm ({el.thickness_source})", f">= {rule['limit_mm']} mm"

    elif check == "min_depth_over_span":
        if not el.depth_mm or not el.length_mm:
            return None
        needed = el.length_mm / rule["span_ratio"]
        if el.depth_mm < needed:
            return (f"depth {fmt(el.depth_mm)} mm, length {fmt(el.length_mm)} mm",
                    f">= l/{rule['span_ratio']} = {fmt(needed)} mm")

    elif check == "has_material":
        if not el.materials:
            return "no material", "IfcRelAssociatesMaterial present"

    elif check == "has_property":
        if el.fire_rating and el.fire_rating_where.lower().endswith("common"):
            return None
        if el.fire_rating:
            return f"'{el.fire_rating}' only in {el.fire_rating_where}", f"{rule['property']} in Pset_*Common"
        return "missing", f"{rule['property']} in Pset_*Common"

    elif check == "in_storey":
        if not el.storey:
            return f"in {el.container}", "contained in IfcBuildingStorey"

    else:
        raise ValueError(f"unknown check '{check}' in rule {rule['id']}")

    return None


def run_rules(rules, elements):
    failures = []
    for rule in rules:
        for el in elements:
            if not applies(rule, el):
                continue
            result = check_one(rule, el)
            if result:
                value, limit = result
                failures.append(Failure(el.guid, el.ifc_class, el.name, el.storey, rule["id"],
                                        rule["description"], value, limit, " ".join(rule["source"].split())))
    return failures
