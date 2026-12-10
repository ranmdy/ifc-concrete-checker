# IFC concrete checker

A command-line script that reads an IFC building model, pulls out the concrete volume per element type and per storey, and runs a small set of design and data checks against a rules file. It writes a quantities CSV, a failures CSV and a short markdown report for each model.

I built it because quantity take-off and model checking are the two jobs where a BIM model is supposed to save time, and in practice both fall over on the same thing: what the authoring tool actually wrote into the IFC file. I wanted to see how far you get with open tools (IfcOpenShell) and openly licensed models, and to be honest in the output about where the numbers come from and where they can't be trusted.

## What it does

For every IfcSlab, IfcBeam, IfcColumn, IfcWall and IfcFooting in the file it:

1. works out whether the element is concrete from its material assignment (IfcRelAssociatesMaterial). For layered materials, like a wall build-up or a slab on metal deck, only the concrete layers' share of the volume is counted;
2. takes the element's volume from the model itself where there is one (a `Qto_*BaseQuantities` NetVolume or GrossVolume, or Revit's own Volume property for IFC2x3 exports that have no quantity sets), and also computes it from the geometry with `ifcopenshell.geom`;
3. compares the two volumes and flags anything more than 5 % apart;
4. finds the storey through IfcRelContainedInSpatialStructure, going up through assemblies such as an IfcRoof when the element itself isn't placed directly;
5. runs the rules in `rules/concrete_rules.yaml`.

Output goes to `output/<model name>/`:

- `quantities.csv`, one row per concrete element: GlobalId, class, storey, materials, both volumes, the difference, and which volume was used
- `quantities_by_storey.csv`, totals per storey and element type
- `failures.csv`, one row per rule failure: GlobalId, rule, the value found, the limit and where the limit comes from
- `report.md`, which has the same information in a form you can read

## How to run it

Python 3.12, tested with ifcopenshell 0.9.0.

```
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python src/bim_check.py models/Clinic_Structural.ifc
```

Options are `--rules` for a different rules file, `--out` for a different output folder, and `--tolerance` for the percentage that counts as a volume mismatch (default 5). It should run on any IFC2x3 or IFC4 file. The rule tests run with `.venv/bin/python src/test_rules.py`.

## The rules

Each rule in the YAML file names the IFC classes it applies to, the check, the limit and a `source` field saying where the number comes from. Anything marked "office rule" is my own choice for this checker and not a code clause. Lengths are in mm.

| Rule | Check | Limit | Source |
|---|---|---|---|
| COL-MIN-DIM | smallest side of a concrete column | 300 mm | ACI 318-19 cl. 18.7.2.1(a), 12 in for special moment frame columns, applied to all concrete columns |
| SLAB-MIN-THK | concrete slab thickness (not base slabs or slabs on deck) | 125 mm | ACI 318-19 cl. 8.3.1.1, 5 in for two-way slabs without drop panels |
| SLAB-FIRE-REI60 | suspended slab thickness | 80 mm | EN 1992-1-2:2004 Table 5.8, REI 60; assuming every suspended slab needs REI 60 is an office rule |
| WALL-MIN-THK | load-bearing concrete wall thickness | 100 mm | ACI 318-19 Table 11.3.1.1, the 4 in floor for bearing walls |
| BEAM-MIN-DEPTH | beam depth vs length | l/21 | ACI 318-19 Table 9.3.1.1, both ends continuous |
| FOOTING-MIN-THK | footing thickness | 230 mm | ACI 318-19 cl. 13.3.1.2 (6 in above bottom bars) plus 3 in cover from Table 20.5.1.3.1, my own sum |
| MATERIAL-MISSING | element has a material relationship | | office rule |
| FIRE-RATING-MISSING | FireRating in Pset_*Common | | office rule, FireRating is a standard property in IFC4 (ISO 16739-1:2018) |
| NO-STOREY | element is in an IfcBuildingStorey | | office rule |

The code-based ones are screening limits, not design checks. The real clauses depend on span, frame type, steel grade and exposure, which an IFC model usually doesn't carry. I've used the least strict version of each so that a failure means something is clearly off, and a pass doesn't mean the member is fine. I also don't have the full ACI 318-19 or EN 1992-1-2 texts. I checked the clause numbers and values against secondary sources (ACI's own FAQ pages, the City of Los Angeles plan-check list for concrete special moment frames, a UK concrete design guide that reproduces EN 1992-1-2 Table 5.8, and software vendors' ACI 318-19 summaries), so treat them as checked but not read at the source.

## Models I tested on

All five are openly licensed. Details and attribution are in `models/SOURCES.md`.

| File | What it is | Source, licence |
|---|---|---|
| Clinic_Structural.ifc | structural model of a real two-storey medical-dental clinic, Revit 2011 export, IFC2x3, 19 MB | BSI (2020) "Medical-Dental Test Files", buildingSMART International, CC BY 4.0 |
| Duplex_A_20110907.ifc | architectural model of a two-storey duplex, Revit export, IFC2x3 | BSI (2020) "Duplex Apartment Test Files", buildingSMART International, CC BY 4.0 |
| ifc4_Building-Structural.ifc | the small "simple scene" house, SketchUp export, IFC4 | buildingSMART International Sample-Test-Files, CC BY 4.0 |
| ifc2x3_Building-Structural.ifc | the same scene exported as IFC2x3 | same |
| ifc4_Building-Architecture.ifc | architectural part of the same scene, IFC4 | same |

The clinic and duplex come from https://github.com/buildingsmart-community/Community-Sample-Test-Files and the simple scene from https://github.com/buildingSMART/Sample-Test-Files.

## Results

Run on an Apple M5 Mac. The clinic takes 13 to 19 s, everything else takes under 2 s.

| Model | Elements read | Concrete | Concrete volume | Rule failures |
|---|---|---|---|---|
| Clinic_Structural | 1068 | 164 | 781.4 m³ | 632 |
| Duplex_A_20110907 | 93 | 18 | 72.9 m³ | 19 |
| ifc4_Building-Structural | 11 | 1 | 3.69 m³ | 6 |
| ifc2x3_Building-Structural | 11 | 1 | 3.69 m³ | 6 |
| ifc4_Building-Architecture | 7 | 1 | 6.44 m³ | 2 |

Clinic by storey (m³):

| Storey | Slabs | Columns | Walls | Footings | Total |
|---|---|---|---|---|---|
| First Floor | 418.26 | | | 44.70 | 462.96 |
| Second Floor | 110.15 | | | | 110.15 |
| Roof - Main | 4.18 | | | | 4.18 |
| TOF Footing | | 4.33 | 98.41 | 101.40 | 204.14 |
| Total | 532.58 | 4.33 | 98.41 | 146.10 | 781.42 |

I spot-checked a few elements by hand against their Revit type names:

- Duplex foundation wall 140479 is 0.417 m thick, 8.8 m long and 1.25 m high, which gives 4.587 m³. Both Revit's Volume and my mesh volume are 4.587 m³.
- A duplex 900 x 300 strip footing 2.2 m long comes to 0.594 m³ by hand and in the CSV.
- A clinic 2000 x 2000 x 300 pad footing is 1.200 m³.
- The simple scene strip footing is 3.69375 m³ from the triangulated face set, the same in IFC4 and IFC2x3.

Where a model had its own volume and the mesh was a clean closed solid, the two agreed closely: within 0.20 % on all 83 such elements in the clinic, and to the rounding of the CSV (0.1 %) on all 18 in the duplex.

### What the checks turned up

None of the five models fail a dimension rule. The clinic's columns are 400 x 400, its foundation walls are 264 and 300 mm, its slabs on grade are 150 mm and its footings are 300 mm, so they're all above the screening limits. I wrote `src/test_rules.py` to make sure each rule does fire on elements that should fail it.

The failures are all about model data, and those were the more interesting findings:

**Footings with no material.** In both Revit models every footing (96 in the clinic, 7 in the duplex) has no IfcRelAssociatesMaterial. Revit only wrote the material as text in its own property sets (`PSet_Revit_Type_Materials and Finishes` and `PSet_Revit_Materials and Finishes`). Going by the IFC material link alone, 146.1 m³ of footing concrete in the clinic would go missing without any warning. I read the property as a fallback so the volume is counted, but those footings still fail MATERIAL-MISSING because the link should be there.

**Bad footing geometry.** 7 of the clinic's strip footings are exported as IfcFaceBasedSurfaceModel with faces wound inconsistently. Their mesh volume came out 18 % to 288 % higher than Revit's. Splitting one up by hand showed the shells add up to Revit's number, so the geometry is what's wrong. The script now spots this case (see below) and uses Revit's volume for those elements.

**Elements not in a storey.** In the SketchUp models the roof girders and roof slabs belong to an IfcRoof that sits on the IfcSite, not in a storey, so they get no per-storey quantity.

**Pad footings split across two levels.** In the clinic, 38 of the pad footings are contained in "First Floor" and 36 of the same types in "TOF Footing". It looks like they were placed from different levels in Revit. The storey totals are right as far as the IFC file goes, but a QS would expect all footings in one place, and that's worth sending back to the modeller.

**No fire ratings.** Neither Revit model carries FireRating on any concrete element. In the SketchUp scene, the one concrete slab has FireRating `REI30` in Pset_SlabCommon. That's less than the REI 60 I assume in SLAB-FIRE-REI60, but that rule only looks at thickness, so it isn't flagged. Comparing the stated rating against the required one would be a good next check.

**No material at all.** In the clinic, the 461 steel bar joists and the 7 roof slabs (EPDM on insulation on metal deck) have no material anywhere. That is 274 m³ of roof build-up that doesn't affect the concrete total, but the report lists it so nobody has to guess.

## How the volume is chosen

If the model has a volume (a Qto set, or Revit's Volume property), I use it, multiplied by the concrete fraction for layered elements. Otherwise I use the mesh volume from `ifcopenshell.geom`. The mesh volume is the usual signed-tetrahedron sum, which only means anything if the surface is closed and every face points outwards.

To test that, I compute the volume a second time with the mesh shifted by its own bounding box size plus 1 m. For a closed, consistently oriented surface the sum doesn't change when you move it, and for anything else it does. I tried edge matching first, but it rejected SketchUp meshes that have T-junctions, which are fine for volume. The story of how I got there is in `notes/errors.md`. Elements that fail the test are marked "geometry (open mesh, unreliable)" in the CSV.

## Limitations

- The concrete check is a regex on material names ("concrete", "beton", "hormigón", a strength class like C30/37) that excludes "block", "masonry" and "brick". A model that calls its concrete "RC" or "C1" will be missed. A shared mapping file would be better.
- Thickness and column size come from the element's bounding box in its local axes, or from the material layer set where there is one. That works for straight walls, slabs and prismatic columns. It will be wrong for sloped slabs placed in world axes, circular columns (it gives the diameter, which happens to be the right check value) and squat pedestals where the "length" is shorter than the section.
- For beams, the depth is the world-Z extent and the span is the element length. A beam modelled across several supports looks like one long span and may fail BEAM-MIN-DEPTH when it is fine.
- On metal deck slabs I count only the concrete layer above the deck (64 mm in the clinic). Real pours also fill the deck ribs, which depends on the deck profile and isn't in the model. The clinic's second floor would be roughly 1721 m² × 19 mm ≈ 33 m³ more if the ribs were half full. That figure is an estimate, not a result.
- Volumes from Revit's property set are what Revit computed after its own joins and cut-backs, so they can differ from the exported geometry for legitimate reasons. I only treat the geometry as wrong when it fails the closed-solid test.
- Openings, rebar and embedded items are not subtracted beyond what the volume source already does.
- I haven't tried it on an IFC4.3 file or a model exported from Tekla or ArchiCAD.

## Files

```
models/   sample IFC files and SOURCES.md with credits
rules/    concrete_rules.yaml
src/      takeoff.py (reading elements, materials, volumes), checks.py (rules), bim_check.py (CLI and reports), test_rules.py
output/   results from the runs above
notes/    errors.md, the dev diary of what went wrong and how I fixed it
```

## References

- ACI Committee 318 (2019). *Building Code Requirements for Structural Concrete (ACI 318-19) and Commentary.* American Concrete Institute, Farmington Hills, MI.
- CEN (2004). *EN 1992-1-2:2004 Eurocode 2: Design of concrete structures, Part 1-2: General rules, Structural fire design.* European Committee for Standardization, Brussels.
- ISO 16739-1:2018. *Industry Foundation Classes (IFC) for data sharing in the construction and facility management industries, Part 1: Data schema.* (IFC4 ADD2 TC1)
- IfcOpenShell, open source IFC toolkit, https://ifcopenshell.org, version 0.9.0.
- buildingSMART International, Sample-Test-Files, https://github.com/buildingSMART/Sample-Test-Files, CC BY 4.0.
- BSI (2020) "Medical-Dental Test Files" and "Duplex Apartment Test Files", buildingSMART International, https://github.com/buildingsmart-community/Community-Sample-Test-Files, CC BY 4.0.
