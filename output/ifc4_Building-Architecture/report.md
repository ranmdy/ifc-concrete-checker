# Concrete check: ifc4_Building-Architecture.ifc

Schema IFC4, 7 slabs/beams/columns/walls/footings read, 1 of them concrete. Run took 0 s.

## Concrete volume by storey (m³)

| storey | slabs | beams | columns | walls | footings | total |
|---|---|---|---|---|---|---|
| 00 groundfloor | 6.44 | - | - | - | - | 6.44 |
| **total** | 6.44 | 0.00 | 0.00 | 0.00 | 0.00 | **6.44** |

Volumes came from the model's own numbers (Qto sets, or Revit's Volume property) for 1 element(s) and from my own mesh volume for 0. 0 concrete elements have no usable volume and are left out.

## Quantity set vs geometry

1 element(s) had both. 0 differ by more than 5 %.

## Rule failures

| rule | what | failures |
|---|---|---|
| COL-MIN-DIM | Smallest cross-section dimension of a concrete column | 0 |
| SLAB-MIN-THK | Overall thickness of a concrete floor/roof slab | 0 |
| SLAB-FIRE-REI60 | Slab thickness for 60 min separating function | 0 |
| WALL-MIN-THK | Thickness of a load-bearing concrete wall | 0 |
| BEAM-MIN-DEPTH | Beam depth against span (deflection rule of thumb) | 0 |
| FOOTING-MIN-THK | Overall footing thickness | 0 |
| MATERIAL-MISSING | Structural element with no material assigned | 0 |
| FIRE-RATING-MISSING | No FireRating in the element's common property set | 0 |
| NO-STOREY | Element not contained in a building storey | 2 |

### NO-STOREY

Source: Office rule. Per-storey quantities and pour sequencing need every element in an IfcBuildingStorey through IfcRelContainedInSpatialStructure.

| GlobalId | class | name | storey | value | limit |
|---|---|---|---|---|---|
| 0ZTBBPo6f6bxqV2K7Oelrq | IfcSlab | house - roof - slab left | - | in IfcSite 'house - site' | contained in IfcBuildingStorey |
| 12UVOn4wvAJPMUExKdZLb8 | IfcSlab | house - roof - slab right | - | in IfcSite 'house - site' | contained in IfcBuildingStorey |
