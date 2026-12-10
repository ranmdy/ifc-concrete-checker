# Quick checks that the rules fire when they should. None of the sample models
# break the dimension rules, so most of this uses made-up elements.
#   python src/test_rules.py
from pathlib import Path

from checks import load_rules, run_rules
from takeoff import Element, open_model, read_elements, add_geometry

HERE = Path(__file__).resolve().parent.parent
RULES = load_rules(HERE / "rules" / "concrete_rules.yaml")


def fake(ifc_class, group, materials=("Concrete C30/37",), **kw):
    el = Element(guid=f"test-{ifc_class}-{len(kw)}", ifc_class=ifc_class, group=group, name="test",
                 predefined_type=kw.pop("predefined_type", ""), storey="Level 1", container="IfcBuildingStorey 'Level 1'")
    el.materials = list(materials)
    el.concrete_fraction = 1.0 if any("oncrete" in m for m in materials) else 0.0
    el.fire_rating, el.fire_rating_where = "R60", "Pset_ColumnCommon"
    for k, v in kw.items():
        setattr(el, k, v)
    return el


def rules_hit(el):
    return sorted(f.rule_id for f in run_rules(RULES, [el]))


def test_dimension_rules():
    assert rules_hit(fake("IfcColumn", "columns", min_section_mm=250)) == ["COL-MIN-DIM"]
    assert rules_hit(fake("IfcColumn", "columns", min_section_mm=400)) == []
    # a 100x100 timber post is not my problem
    assert rules_hit(fake("IfcColumn", "columns", materials=["Timber"], min_section_mm=100)) == []

    assert rules_hit(fake("IfcSlab", "slabs", predefined_type="FLOOR", thickness_mm=100)) == ["SLAB-MIN-THK"]
    assert rules_hit(fake("IfcSlab", "slabs", predefined_type="FLOOR", thickness_mm=70)) == ["SLAB-FIRE-REI60", "SLAB-MIN-THK"]
    assert rules_hit(fake("IfcSlab", "slabs", predefined_type="BASESLAB", thickness_mm=100)) == []
    deck = fake("IfcSlab", "slabs", materials=["Concrete", "Metal - Decking"], predefined_type="FLOOR", thickness_mm=102)
    assert rules_hit(deck) == []

    assert rules_hit(fake("IfcWall", "walls", thickness_mm=90, load_bearing=True)) == ["WALL-MIN-THK"]
    assert rules_hit(fake("IfcWall", "walls", thickness_mm=90, load_bearing=False)) == []
    # 99.5 mm is a 100 mm wall that came out of the exporter slightly short
    assert rules_hit(fake("IfcWall", "walls", thickness_mm=99.5, load_bearing=True)) == []

    assert rules_hit(fake("IfcBeam", "beams", depth_mm=300, length_mm=8000)) == ["BEAM-MIN-DEPTH"]
    assert rules_hit(fake("IfcBeam", "beams", depth_mm=450, length_mm=8000)) == []

    assert rules_hit(fake("IfcFooting", "footings", thickness_mm=200)) == ["FOOTING-MIN-THK"]
    assert rules_hit(fake("IfcFooting", "footings", thickness_mm=300)) == []


def test_data_rules():
    no_mat = fake("IfcBeam", "beams", materials=[], depth_mm=500, length_mm=6000)
    assert rules_hit(no_mat) == ["MATERIAL-MISSING"]

    no_fire = fake("IfcColumn", "columns", min_section_mm=400)
    no_fire.fire_rating = ""
    assert rules_hit(no_fire) == ["FIRE-RATING-MISSING"]

    loose = fake("IfcFooting", "footings", thickness_mm=400)
    loose.storey, loose.container = "", "IfcSite 'site'"
    assert rules_hit(loose) == ["NO-STOREY"]


def test_buildingsmart_sample():
    # strip footing in the buildingSMART simple scene, checked by hand from the
    # triangulated face set: 3.69375 m3
    model = open_model(HERE / "models" / "ifc4_Building-Structural.ifc")
    elements = read_elements(model)
    add_geometry(model, elements)
    concrete = [e for e in elements if e.is_concrete]
    assert len(concrete) == 1 and concrete[0].ifc_class == "IfcFooting"
    assert abs(concrete[0].concrete_volume[0] - 3.69375) < 1e-6
    assert concrete[0].geom_closed
    assert sorted(set(f.rule_id for f in run_rules(RULES, elements))) == ["NO-STOREY"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
