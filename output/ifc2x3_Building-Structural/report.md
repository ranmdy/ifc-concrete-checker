# Concrete check: ifc2x3_Building-Structural.ifc

Schema IFC2X3, 11 slabs/beams/columns/walls/footings read, 1 of them concrete. Run took 0 s.

## Concrete volume by storey (m³)

| storey | slabs | beams | columns | walls | footings | total |
|---|---|---|---|---|---|---|
| 00 groundfloor | - | - | - | - | 3.69 | 3.69 |
| **total** | 0.00 | 0.00 | 0.00 | 0.00 | 3.69 | **3.69** |

Volumes came from the model's own numbers (Qto sets, or Revit's Volume property) for 0 element(s) and from my own mesh volume for 1. 0 concrete elements have no usable volume and are left out.

## Quantity set vs geometry

No element had both a quantity set volume and a mesh volume, so nothing to compare.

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
| NO-STOREY | Element not contained in a building storey | 6 |

### NO-STOREY

Source: Office rule. Per-storey quantities and pour sequencing need every element in an IfcBuildingStorey through IfcRelContainedInSpatialStructure.

| GlobalId | class | name | storey | value | limit |
|---|---|---|---|---|---|
| 0fqX614OH1YO1Njdxms2$Q | IfcBeam | girder | - | in IfcSite 'environment - site' | contained in IfcBuildingStorey |
| 0rh7bRO0L9fg1NzgGKU$Ut | IfcBeam | girder | - | in IfcSite 'environment - site' | contained in IfcBuildingStorey |
| 3roxUKbVv98xiUcl22_T07 | IfcBeam | girder | - | in IfcSite 'environment - site' | contained in IfcBuildingStorey |
| 0Lvk$Qa81D5et3l3a4S9Vk | IfcBeam | girder | - | in IfcSite 'environment - site' | contained in IfcBuildingStorey |
| 2ddLgAnQf4mBfh5IpUp54U | IfcBeam | girder | - | in IfcSite 'environment - site' | contained in IfcBuildingStorey |
| 2fjJuPht9EIQaZQYZfC1Op | IfcBeam | girder | - | in IfcSite 'environment - site' | contained in IfcBuildingStorey |
