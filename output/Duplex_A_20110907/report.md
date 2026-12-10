# Concrete check: Duplex_A_20110907.ifc

Schema IFC2X3, 93 slabs/beams/columns/walls/footings read, 18 of them concrete. Run took 1 s.

## Concrete volume by storey (m³)

| storey | slabs | beams | columns | walls | footings | total |
|---|---|---|---|---|---|---|
| Level 1 | 24.10 | - | - | - | - | 24.10 |
| T/FDN | - | - | - | 32.29 | 16.53 | 48.82 |
| **total** | 24.10 | 0.00 | 0.00 | 32.29 | 16.53 | **72.92** |

Volumes came from the model's own numbers (Qto sets, or Revit's Volume property) for 18 element(s) and from my own mesh volume for 0. 0 concrete elements have no usable volume and are left out.

7 of the concrete elements (16.53 m³) have no material relationship and were only identified from a material name written into a property set. They are in the totals but still show up under MATERIAL-MISSING.

Not in the table: elements with no material anywhere, which I can't call concrete or not. That's 1 IfcSlab (60.75 m³). Look at MATERIAL-MISSING below before trusting the total.

## Quantity set vs geometry

18 element(s) had both. 0 differ by more than 5 %.

## Rule failures

| rule | what | failures |
|---|---|---|
| COL-MIN-DIM | Smallest cross-section dimension of a concrete column | 0 |
| SLAB-MIN-THK | Overall thickness of a concrete floor/roof slab | 0 |
| SLAB-FIRE-REI60 | Slab thickness for 60 min separating function | 0 |
| WALL-MIN-THK | Thickness of a load-bearing concrete wall | 0 |
| BEAM-MIN-DEPTH | Beam depth against span (deflection rule of thumb) | 0 |
| FOOTING-MIN-THK | Overall footing thickness | 0 |
| MATERIAL-MISSING | Structural element with no material assigned | 8 |
| FIRE-RATING-MISSING | No FireRating in the element's common property set | 11 |
| NO-STOREY | Element not contained in a building storey | 0 |

### MATERIAL-MISSING

Source: Office rule. Quantity take-off depends on IfcRelAssociatesMaterial (IFC4 schema, IfcMaterialResource), so an element without one is invisible to the concrete totals.

| GlobalId | class | name | storey | value | limit |
|---|---|---|---|---|---|
| 3ThA22djr8AQQ9eQMA5s7I | IfcSlab | Basic Roof:Live Roof over Wood Joist Flat Roof:184483 | Roof | no material | IfcRelAssociatesMaterial present |
| 0kF45Qs8L9PAM9kmb1lT5d | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:186596 | T/FDN | no material | IfcRelAssociatesMaterial present |
| 0kF45Qs8L9PAM9kmb1lT5l | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:186604 | T/FDN | no material | IfcRelAssociatesMaterial present |
| 0kF45Qs8L9PAM9kmb1lT5t | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:186612 | T/FDN | no material | IfcRelAssociatesMaterial present |
| 0kF45Qs8L9PAM9kmb1lT5$ | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:186620 | T/FDN | no material | IfcRelAssociatesMaterial present |
| 0kF45Qs8L9PAM9kmb1lT2B | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:186632 | T/FDN | no material | IfcRelAssociatesMaterial present |
| 0kF45Qs8L9PAM9kmb1lT2N | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:186644 | T/FDN | no material | IfcRelAssociatesMaterial present |
| 0kF45Qs8L9PAM9kmb1lT2Z | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:186656 | T/FDN | no material | IfcRelAssociatesMaterial present |

### FIRE-RATING-MISSING

Source: Office rule. FireRating is a standard property of Pset_ColumnCommon, Pset_BeamCommon, Pset_SlabCommon and Pset_WallCommon in IFC4 (ISO 16739-1:2018). Structural members should carry it so the fire engineer can check them.

| GlobalId | class | name | storey | value | limit |
|---|---|---|---|---|---|
| 2O2Fr$t4X7Zf8NOew3FK4F | IfcSlab | Floor:127mm Slab on Grade:141232 | Level 1 | missing | FireRating in Pset_*Common |
| 2O2Fr$t4X7Zf8NOew3FKcz | IfcSlab | Floor:127mm Slab on Grade:143106 | Level 1 | missing | FireRating in Pset_*Common |
| 1CZILmCaHETO8tf3SgGEWh | IfcSlab | Floor:150mm Exterior Slab on Grade:216507 | Level 1 | missing | FireRating in Pset_*Common |
| 1CZILmCaHETO8tf3SgGEXu | IfcSlab | Floor:150mm Exterior Slab on Grade:216552 | Level 1 | missing | FireRating in Pset_*Common |
| 2O2Fr$t4X7Zf8NOew3FK80 | IfcWallStandardCase | Basic Wall:Foundation - Concrete (417mm):140479 | T/FDN | missing | FireRating in Pset_*Common |
| 2O2Fr$t4X7Zf8NOew3FK9N | IfcWallStandardCase | Basic Wall:Foundation - Concrete (417mm):140520 | T/FDN | missing | FireRating in Pset_*Common |
| 2O2Fr$t4X7Zf8NOew3FKEr | IfcWallStandardCase | Basic Wall:Foundation - Concrete (417mm):140554 | T/FDN | missing | FireRating in Pset_*Common |
| 2O2Fr$t4X7Zf8NOew3FKE5 | IfcWallStandardCase | Basic Wall:Foundation - Concrete (417mm):140602 | T/FDN | missing | FireRating in Pset_*Common |
| 2O2Fr$t4X7Zf8NOew3FK3E | IfcWallStandardCase | Basic Wall:Foundation - Concrete (435mm):140913 | T/FDN | missing | FireRating in Pset_*Common |
| 2O2Fr$t4X7Zf8NOew3FK04 | IfcWallStandardCase | Basic Wall:Foundation - Concrete (435mm):140987 | T/FDN | missing | FireRating in Pset_*Common |
| 2O2Fr$t4X7Zf8NOew3FK1b | IfcWallStandardCase | Basic Wall:Foundation - Concrete (435mm):141018 | T/FDN | missing | FireRating in Pset_*Common |
