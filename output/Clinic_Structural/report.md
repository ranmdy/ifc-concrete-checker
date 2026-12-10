# Concrete check: Clinic_Structural.ifc

Schema IFC2X3, 1068 slabs/beams/columns/walls/footings read, 164 of them concrete. Run took 10 s.

## Concrete volume by storey (m³)

| storey | slabs | beams | columns | walls | footings | total |
|---|---|---|---|---|---|---|
| First Floor | 418.26 | - | - | - | 44.70 | 462.96 |
| Roof - Main | 4.18 | - | - | - | - | 4.18 |
| Second Floor | 110.15 | - | - | - | - | 110.15 |
| TOF Footing | - | - | 4.33 | 98.41 | 101.40 | 204.14 |
| **total** | 532.58 | 0.00 | 4.33 | 98.41 | 146.10 | **781.42** |

Volumes came from the model's own numbers (Qto sets, or Revit's Volume property) for 90 element(s) and from my own mesh volume for 74. 0 concrete elements have no usable volume and are left out.

96 of the concrete elements (146.10 m³) have no material relationship and were only identified from a material name written into a property set. They are in the totals but still show up under MATERIAL-MISSING.

Not in the table: elements with no material anywhere, which I can't call concrete or not. That's 461 IfcBeam (5.14 m³), 7 IfcSlab (274.43 m³). Look at MATERIAL-MISSING below before trusting the total.

## Quantity set vs geometry

90 element(s) had both. 7 differ by more than 5 %.

| GlobalId | class | name | model m³ | from | geometry m³ | closed mesh | diff % |
|---|---|---|---|---|---|---|---|
| 30URw5qYD7VfcU$zAl5aeH | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:224398 | 4.117 | PSet_Revit_Dimensions.Volume | 15.955 | no | +287.5 |
| 3saVcraO9CJRqkF0xoe8Ya | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:146902 | 3.645 | PSet_Revit_Dimensions.Volume | 9.855 | no | +170.4 |
| 30URw5qYD7VfcU$zAl5afk | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:224497 | 11.378 | PSet_Revit_Dimensions.Volume | 29.851 | no | +162.4 |
| 3saVcraO9CJRqkF0xoe8ZK | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:146854 | 7.044 | PSet_Revit_Dimensions.Volume | 13.600 | no | +93.1 |
| 0LUbnfayLC5AVf6sOTiwMN | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:224154 | 1.278 | PSet_Revit_Dimensions.Volume | 2.316 | no | +81.2 |
| 3saVcraO9CJRqkF0xoe8Ze | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:146842 | 4.979 | PSet_Revit_Dimensions.Volume | 8.338 | no | +67.5 |
| 3saVcraO9CJRqkF0xoe8Z0 | IfcFooting | Wall Foundation:Bearing Footing - 900 x 300:146866 | 3.796 | PSet_Revit_Dimensions.Volume | 4.498 | no | +18.5 |

7 of these have a mesh that isn't a clean closed solid (open, or faces wound the wrong way), so the geometry number is the wrong one there, not the model's.

## Rule failures

| rule | what | failures |
|---|---|---|
| COL-MIN-DIM | Smallest cross-section dimension of a concrete column | 0 |
| SLAB-MIN-THK | Overall thickness of a concrete floor/roof slab | 0 |
| SLAB-FIRE-REI60 | Slab thickness for 60 min separating function | 0 |
| WALL-MIN-THK | Thickness of a load-bearing concrete wall | 0 |
| BEAM-MIN-DEPTH | Beam depth against span (deflection rule of thumb) | 0 |
| FOOTING-MIN-THK | Overall footing thickness | 0 |
| MATERIAL-MISSING | Structural element with no material assigned | 564 |
| FIRE-RATING-MISSING | No FireRating in the element's common property set | 68 |
| NO-STOREY | Element not contained in a building storey | 0 |

### MATERIAL-MISSING

Source: Office rule. Quantity take-off depends on IfcRelAssociatesMaterial (IFC4 schema, IfcMaterialResource), so an element without one is invisible to the concrete totals.

| GlobalId | class | name | storey | value | limit |
|---|---|---|---|---|---|
| 0VsgkmPnbAuO2d6$Acv6Id | IfcSlab | Basic Roof:EPDM Membrane on Rigid Insul on Metal Deck:192693 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 1qmIE0AT530u6nHie7uwmF | IfcSlab | Basic Roof:EPDM Membrane on Rigid Insul on Metal Deck:234334 | Roof - Main | no material | IfcRelAssociatesMaterial present |
| 22_kIllv127wWuzeSbBoPm | IfcSlab | Basic Roof:EPDM Membrane on Rigid Insul on Metal Deck:190761 | Roof - Main | no material | IfcRelAssociatesMaterial present |
| 3R2xqSpSb6wxaYrNqlG$vR | IfcSlab | Basic Roof:EPDM Membrane on Rigid Insul on Metal Deck:234248 | Roof - Main | no material | IfcRelAssociatesMaterial present |
| 1qPR37XKvCSO5N6BiX3XUG | IfcSlab | Basic Roof:EPDM Membrane on Rigid Insul on Metal Deck:234050 | Roof - Main | no material | IfcRelAssociatesMaterial present |
| 30p3vwvQ9DnhwTF3lHIih8 | IfcSlab | Basic Roof:EPDM Membrane on Rigid Insul on Metal Deck:234228 | Roof - Main | no material | IfcRelAssociatesMaterial present |
| 2oJ$jhEMn3nhAqn0NbtYKu | IfcSlab | Basic Roof:EPDM Membrane on Rigid Insul on Metal Deck:192254 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 2lH_RQeBDBG8rH6PWO_62x | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:220116 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 2lH_RQeBDBG8rH6PWO_62w | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:220117 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 2LX158HAHA$f07Y9Ra1FTe | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:225612 | First Floor | no material | IfcRelAssociatesMaterial present |
| 2lH_RQeBDBG8rH6PWO_62h | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:220100 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 2lH_RQeBDBG8rH6PWO_63U | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:220081 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjwzGE | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:189399 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 2LX158HAHA$f07Y9Ra1FQV | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:225467 | First Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjwzGC | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:189397 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 2LX158HAHA$f07Y9Ra1FTl | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:225611 | First Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjw_FW | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:185401 | First Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjw_Eo | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:185451 | First Floor | no material | IfcRelAssociatesMaterial present |
| 2lH_RQeBDBG8rH6PWO_63V | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:220080 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjw_Hh | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:185266 | First Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjw_Hg | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:185267 | First Floor | no material | IfcRelAssociatesMaterial present |
| 2lH_RQeBDBG8rH6PWO_60K | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:220027 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjwzGA | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:189395 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 2lH_RQeBDBG8rH6PWO_62v | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:220118 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjwzGF | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:189398 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjwzDk | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:189623 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjw_CA | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:185555 | First Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjwzDj | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:189620 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 1JAILMC4DFlvhFr7yZdoXr | IfcBeam | M_K-Series Bar Joist-Rod Web:10K1:10K1:228924 | First Floor | no material | IfcRelAssociatesMaterial present |
| 2Uhw1he2z3UO$DBmBugLvA | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:190259 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 2lH_RQeBDBG8rH6PWO_63o | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:220061 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 2lH_RQeBDBG8rH6PWO_63p | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:220060 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 2LX158HAHA$f07Y9Ra1FTh | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:225615 | First Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjw_FX | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:185400 | First Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjw_GU | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:185287 | First Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjw_Ep | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:185450 | First Floor | no material | IfcRelAssociatesMaterial present |
| 1LjG5joarCGOsly5yT5geN | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:189973 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 2lH_RQeBDBG8rH6PWO_62k | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:220097 | Second Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjw_CD | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:185556 | First Floor | no material | IfcRelAssociatesMaterial present |
| 0NwXg6Ayr9z88KpqSjw_Hi | IfcBeam | M_K-Series Bar Joist-Rod Web:14K1:14K1:185269 | First Floor | no material | IfcRelAssociatesMaterial present |

524 more in the failures CSV.

### FIRE-RATING-MISSING

Source: Office rule. FireRating is a standard property of Pset_ColumnCommon, Pset_BeamCommon, Pset_SlabCommon and Pset_WallCommon in IFC4 (ISO 16739-1:2018). Structural members should carry it so the fire engineer can check them.

| GlobalId | class | name | storey | value | limit |
|---|---|---|---|---|---|
| 3yX498NoH6cAogvPd4Mk$Y | IfcSlab | Floor:64mm Concrete With 38mm Metal Deck:164823 | Second Floor | missing | FireRating in Pset_*Common |
| 2XnCNfbvb5mfgxvK1MPFfM | IfcSlab | Floor:150mm Slab on Grade:164090 | First Floor | missing | FireRating in Pset_*Common |
| 04P9YDzmrE2hYqZJi1w5iG | IfcSlab | Floor:150mm Slab on Grade:235000 | First Floor | missing | FireRating in Pset_*Common |
| 1lGrrtZObD3BCuxBCd$E_H | IfcSlab | Floor:150mm Exterior Slab on Grade:240432 | First Floor | missing | FireRating in Pset_*Common |
| 2lH_RQeBDBG8rH6PWO_5fC | IfcSlab | Floor:150mm Slab on Grade:221475 | First Floor | missing | FireRating in Pset_*Common |
| 0EBxs8wY934BfjQnQnJP9Z | IfcSlab | Floor:64mm Concrete With 38mm Metal Deck:235649 | Roof - Main | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pY | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229647 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pZ | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229646 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0p9 | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229668 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pr | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229656 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pw | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229655 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0p5 | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229672 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0p$ | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229650 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0p0 | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229677 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pu | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229653 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0py | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229649 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pn | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229660 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pB | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229670 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pv | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229652 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0p8 | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229669 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0p3 | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229678 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0p4 | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229673 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pA | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229671 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pE | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229667 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pq | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229657 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pF | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229666 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0px | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229654 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pS | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229681 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0p2 | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229679 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pT | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229680 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pz | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229648 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pt | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229658 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0p7 | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229674 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pm | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229661 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pC | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229665 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0p6 | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229675 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0p_ | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229651 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0pp | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229662 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0ps | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229659 | TOF Footing | missing | FireRating in Pset_*Common |
| 2sNe4zweD6$gxBqyrJS0p1 | IfcColumn | M_Concrete-Rectangular-Column:400 x 400mm:400 x 400mm:229676 | TOF Footing | missing | FireRating in Pset_*Common |

28 more in the failures CSV.
