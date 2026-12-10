import multiprocessing
import re
from dataclasses import dataclass, field

import numpy as np
import ifcopenshell
import ifcopenshell.geom
import ifcopenshell.util.element as ue
import ifcopenshell.util.shape as us
import ifcopenshell.util.unit as uu

# IfcWallStandardCase is a subtype of IfcWall, so by_type("IfcWall") already
# picks it up in both IFC2x3 and IFC4.
ELEMENT_GROUPS = {
    "IfcSlab": "slabs",
    "IfcBeam": "beams",
    "IfcColumn": "columns",
    "IfcWall": "walls",
    "IfcFooting": "footings",
}

CONCRETE_WORDS = re.compile(r"concrete|beton|béton|hormig|\bC\d{2}/\d{2}\b", re.I)
# "Masonry - Concrete Block" is CMU, not cast concrete
NOT_CONCRETE = re.compile(r"block|masonry|cmu|brick|aerated", re.I)


def is_concrete_material(material):
    name = material.Name or ""
    category = getattr(material, "Category", None) or ""  # IFC4 only
    if NOT_CONCRETE.search(name):
        return False
    return bool(CONCRETE_WORDS.search(name) or CONCRETE_WORDS.search(category))


@dataclass
class Element:
    guid: str
    ifc_class: str
    group: str
    name: str
    predefined_type: str
    storey: str = ""
    materials: list = field(default_factory=list)
    concrete_fraction: float = 0.0
    fraction_note: str = ""
    layer_thickness_mm: float = None
    qto_volume: float = None
    qto_name: str = ""
    geom_volume: float = None
    geom_note: str = ""
    thickness_mm: float = None
    thickness_source: str = ""
    min_section_mm: float = None
    depth_mm: float = None
    length_mm: float = None
    load_bearing: object = None
    fire_rating: str = ""
    fire_rating_where: str = ""

    @property
    def is_concrete(self):
        return self.concrete_fraction > 0

    @property
    def concrete_volume(self):
        # Prefer the exporter's NetVolume since that's what the designer's
        # tool computed; fall back to my own mesh volume.
        if self.qto_volume is not None:
            return self.qto_volume * self.concrete_fraction, "qto"
        if self.geom_volume is not None:
            return self.geom_volume * self.concrete_fraction, "geometry"
        return None, "none"

    @property
    def volume_diff_pct(self):
        if self.qto_volume and self.geom_volume is not None:
            return (self.geom_volume - self.qto_volume) / self.qto_volume * 100
        return None


def material_breakdown(element, length_scale):
    """Returns ([(material, fraction)], note, layer_total_mm)."""
    mat = ue.get_material(element, should_skip_usage=True)
    if mat is None:
        return [], "", None

    if mat.is_a("IfcMaterial"):
        return [(mat, 1.0)], "", None

    if mat.is_a("IfcMaterialLayerSet"):
        layers = [l for l in mat.MaterialLayers if l.Material]
        total = sum(l.LayerThickness or 0 for l in mat.MaterialLayers)
        if total <= 0:
            return [(l.Material, 1 / len(layers)) for l in layers], "layer thickness zero, split evenly", None
        parts = [(l.Material, (l.LayerThickness or 0) / total) for l in layers]
        return parts, "", total * length_scale * 1000

    if mat.is_a("IfcMaterialProfileSet"):
        mats = [p.Material for p in mat.MaterialProfiles if p.Material]
        return [(m, 1 / len(mats)) for m in mats], "", None

    if mat.is_a("IfcMaterialConstituentSet"):
        cons = [c for c in mat.MaterialConstituents if c.Material]
        if all(c.Fraction for c in cons):
            return [(c.Material, c.Fraction) for c in cons], "", None
        return [(c.Material, 1 / len(cons)) for c in cons], "constituent fractions missing, split evenly", None

    if mat.is_a("IfcMaterialList"):
        # No thicknesses in a material list, so I can't split the volume.
        # Count the whole element if any listed material is concrete.
        mats = list(mat.Materials)
        if len(mats) == 1:
            return [(mats[0], 1.0)], "", None
        return [(m, None) for m in mats], "material list, volume not split", None

    return [], f"unhandled material type {mat.is_a()}", None


def find_storey(element):
    container = ue.get_container(element)
    if container is None:
        # parts of an assembly (e.g. slabs inside an IfcRoof) hang off the parent
        parent = ue.get_aggregate(element)
        if parent is not None:
            container = ue.get_container(parent)
    if container is not None and container.is_a("IfcBuildingStorey"):
        return container.Name or container.GlobalId
    return ""


def common_props(element):
    psets = ue.get_psets(element, psets_only=True)
    common = {k: v for k, v in psets.items() if k.lower().startswith("pset_") and k.lower().endswith("common")}
    load_bearing = None
    fire = ""
    where = ""
    for name, props in common.items():
        if props.get("LoadBearing") is not None:
            load_bearing = props["LoadBearing"]
        if props.get("FireRating") not in (None, ""):
            fire, where = str(props["FireRating"]), name
    if not fire:
        # Revit puts "Fire Rating" in its own psets; worth reporting even
        # though it isn't where the standard says it should be.
        for name, props in psets.items():
            for key, value in props.items():
                if re.fullmatch(r"fire\s*rating", key, re.I) and value not in (None, ""):
                    fire, where = str(value), name
                    break
            if fire:
                break
    return load_bearing, fire, where


def qto_volume(element, volume_scale):
    qtos = ue.get_psets(element, qtos_only=True)
    for key in ("NetVolume", "GrossVolume"):
        for name, props in qtos.items():
            value = props.get(key)
            if isinstance(value, (int, float)) and value > 0:
                return value * volume_scale, f"{name}.{key}"
    return None, ""


def read_elements(model):
    length_scale = uu.calculate_unit_scale(model)  # project length unit -> metres
    volume_scale = uu.calculate_unit_scale(model, "VOLUMEUNIT")

    elements = []
    seen = set()
    for ifc_class, group in ELEMENT_GROUPS.items():
        for el in model.by_type(ifc_class):
            if el.id() in seen:
                continue
            seen.add(el.id())
            item = Element(
                guid=el.GlobalId,
                ifc_class=el.is_a(),
                group=group,
                name=el.Name or "",
                predefined_type=str(ue.get_predefined_type(el) or ""),
            )
            parts, note, layer_mm = material_breakdown(el, length_scale)
            item.materials = [m.Name for m, _ in parts]
            item.fraction_note = note
            item.layer_thickness_mm = layer_mm
            if layer_mm and group in ("slabs", "walls"):
                # the designed build-up beats a bounding box
                item.thickness_mm, item.thickness_source = layer_mm, "material layers"
            concrete = [(m, f) for m, f in parts if is_concrete_material(m)]
            if concrete:
                if any(f is None for _, f in concrete):
                    item.concrete_fraction = 1.0
                else:
                    item.concrete_fraction = sum(f for _, f in concrete)
            item.storey = find_storey(el)
            item.load_bearing, item.fire_rating, item.fire_rating_where = common_props(el)
            item.qto_volume, item.qto_name = qto_volume(el, volume_scale)
            elements.append(item)
    return elements


def add_geometry(model, elements, only_concrete=True):
    targets = [e for e in elements if e.is_concrete or not only_concrete]
    if not targets:
        return
    by_guid = {e.guid: e for e in targets}
    ifc_targets = [model.by_guid(g) for g in by_guid]

    settings = ifcopenshell.geom.settings()
    # local coords so the bounding box lines up with the element's own axes
    settings.set("use-world-coords", False)

    it = ifcopenshell.geom.iterator(settings, model, multiprocessing.cpu_count(), include=ifc_targets)
    done = set()
    if it.initialize():
        while True:
            shape = it.get()
            item = by_guid.get(shape.guid)
            if item is not None:
                measure(item, shape)
                done.add(shape.guid)
            if not it.next():
                break
    for guid, item in by_guid.items():
        if guid not in done:
            item.geom_note = "no body geometry"


def measure(item, shape):
    geometry = shape.geometry
    verts = us.get_vertices(geometry)
    if len(verts) == 0:
        item.geom_note = "empty mesh"
        return

    volume = us.get_volume(geometry)
    if volume <= 0:
        # inside-out or open mesh, the signed volume is meaningless
        item.geom_note = f"bad mesh volume {volume:.4f}"
    else:
        item.geom_volume = volume

    local = np.sort(verts.max(axis=0) - verts.min(axis=0)) * 1000
    matrix = us.get_shape_matrix(shape)
    world = verts @ matrix[:3, :3].T + matrix[:3, 3]
    world_z = (world[:, 2].max() - world[:, 2].min()) * 1000

    # Smallest local extent = thickness for slabs/walls/footings and the
    # smaller section side for columns. Breaks for squat pedestals and odd
    # placements, noted in the README.
    item.min_section_mm = local[0]
    item.length_mm = local[2]
    item.depth_mm = world_z
    if item.thickness_mm is None:
        item.thickness_mm, item.thickness_source = local[0], "geometry bbox"


def open_model(path):
    return ifcopenshell.open(str(path))
