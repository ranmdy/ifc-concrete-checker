# Errors and fixes

Running log of everything that broke while building this. Newest at the bottom.

## 2026-12-09

**uv install hung for 5+ minutes.** `uv pip install ifcopenshell pyyaml numpy` sat there with no output. `ps` showed three other uv installs running at the same time (torch, open3d, ultralytics for my other projects), all pointing at the same default uv cache. Looked like they were queueing on the cache lock and all fighting over a slow connection (PyPI's simple index took 11 s to return, about 12 KB/s). Killed my install and re-ran it with its own cache dir (`UV_CACHE_DIR=...`) so it didn't wait on the others. Still slow because of the bandwidth, but it was moving.

**`timeout: command not found`.** Tried to wrap the install in `timeout 280`, which is GNU coreutils, not on macOS by default. Dropped it.

**Sample IFC files came down as 130 byte files.** Listing the buildingsmart-community/Community-Sample-Test-Files repo through the GitHub API gave sizes of ~130 bytes for every model. Those are Git LFS pointer files, not the models. Raw links give you the pointer too. Fixed by downloading from `media.githubusercontent.com/media/...` instead, which resolves LFS. Clinic_Structural.ifc came out at 19 MB which is about right.

## 2026-12-10

**Install finally went through, ifcopenshell 0.9.0.post1.** Same command as yesterday with the private cache, it just needed the cache to be mostly filled already. Took a few minutes, no errors.

**Beams in the buildingSMART sample "not in a storey".** First run on ifc4_Building-Structural.ifc flagged all six girders under NO-STOREY. Thought my storey lookup was broken. It wasn't: the girders are aggregated into an IfcRoof and the roof is contained in the IfcSite, not in a storey. So the rule is right, but "not in a storey" wasn't helpful. Changed the value column to say where the element actually sits ("in IfcSite 'house - site'").

**Duplex footings dropped out of the totals with no warning.** Seven "Bearing Footing - 900 x 300" strip footings have no IfcRelAssociatesMaterial at all, so they weren't concrete and weren't anything. MATERIAL-MISSING caught them but the quantity table just looked complete. Added a line to the report with the count and volume of elements that have no material, split by class.

**Revit footings only carry their material as a property.** In both Revit models the footings have no material relationship, but Revit wrote "Concrete - Cast In Situ" into `PSet_Revit_Type_Materials and Finishes` -> Material (strip footings) or `PSet_Revit_Materials and Finishes` -> Footing Material (pad footings). Added a fallback that reads any property whose key ends in "Material". Revit also writes junk rows where the value equals the key ("Material": "Material") so those are skipped. Elements found this way go in the totals but still fail MATERIAL-MISSING, because the proper link is still missing. Clinic concrete went from 68 to 164 elements.

**No quantity sets in the Revit IFC2x3 exports.** No Qto_* or BaseQuantities on any structural element, so the "compare qto vs geometry" part had nothing to compare. Revit does write its own Volume into `PSet_Revit_Dimensions`. Not a standard quantity set, but it is the authoring tool's number, so I use it as the model's volume and label it with where it came from.

**Composite deck slabs failed the 125 mm slab rule.** "Floor:64mm Concrete With 38mm Metal Deck" is 102 mm overall and failed SLAB-MIN-THK. That's a false positive, the ACI 8.3.1.1 limit is for two-way slabs and these are one-way slabs on metal deck. Added `skip_if_material_contains: deck` to that rule.

**Strip footing mesh volumes 2-4x too big.** After the Revit Volume comparison went in, 7 clinic strip footings came out +18 % to +288 % against Revit. Their body is an IfcFaceBasedSurfaceModel. First guess was an open mesh, so I added a check that every edge is shared by two triangles. They passed it. Split one footing into connected pieces: 6 shells, each with a bounding box of about 0.9 x 0.3 x some length, adding up to about 4.2 m3, which matches Revit's 4.117. But the signed volume of each piece was negative and changed when I moved the mesh (15.96 m3 in local coords, 64.7 in world coords). So the faces are wound inconsistently. Some point in, some out. The mesh volume is garbage and Revit is right.

**My first closed-mesh fix broke a good mesh.** Switched the check to directed edges (each a->b once, with b->a on the neighbour). That caught the Revit footings, but it also failed the SketchUp footing in the buildingSMART sample. That mesh has T-junctions (one edge split into two on the neighbouring triangle), and its volume is fine. Ended up with a simpler test: for a closed, outward-facing surface the signed volume doesn't change when you move the mesh. Compute it twice, once shifted by the bbox size plus 1 m, and compare. Clean solids agree to rounding. The bad Revit footings change by a lot. Now only those 7 are flagged as unreliable, and their volume comes from Revit.

**Wrong guess about pad footings on First Floor.** In the first README draft I wrote that Revit keeps isolated footings on the level of the column above. Checked before committing: of the 74 pad footings, 38 sit on "First Floor" and 36 of the very same types sit on "TOF Footing". So it isn't a Revit rule, the model is just inconsistent. Fixed the README to say that.

**Dimension rules never fired on any sample model.** Not a bug, but it means the six code-based rules weren't tested by real data. Wrote `src/test_rules.py` with made-up elements on both sides of each limit (plus the deck slab skip, the 1 mm slack on thickness and a timber column that should be ignored), and one test against the buildingSMART footing volume. All pass.

**"1 elements had both" in the report.** Cosmetic, fixed the plural.

## 2026-12-25

Final pass over the README before leaving the repo alone. Reran all five models and the tests first: all numbers in the README came out the same (781.42, 72.92, 3.69, 3.69, 6.44 m3) and the three tests still pass. Things I found wrong or missing in the write-up itself:

**Run time was quoted from a busy machine.** README said the clinic takes 13 to 19 s. Those runs were while other sessions were hammering the CPU. On an idle machine it is 5 s. Reworded to say both.

**ifcopenshell.org doesn't answer from here.** Two tries with a 40 s timeout, same for docs.ifcopenshell.org. Can't tell if it's my network or the site, so I swapped the reference to the GitHub repo (which loads) and gave the licence, LGPL-3.0. The other three links return 200.

**Version string.** README said ifcopenshell 0.9.0, the installed package reports 0.9.0.post1. Fixed.

**Claim I hadn't tested.** The README said a circular column's bounding box gives the right value for the column check. That's reasoning, not something I ran, there is no round column in any of the five models. Said so in the limitations.

**Limitations I'd left out.** Only five IFC classes are read (piles, stairs, ramps, IfcMember, IfcPlate are skipped). Footing "thickness" is the smallest bbox side, so a narrow deep footing would be misread. The bbox is axis-aligned in the local frame, so a section rotated inside it is over-measured. Added all three.

**Roof build-up called "not concrete" as if it was known.** 274 m3 of roof slabs have no material at all. Calling them non-concrete is my assumption from the type name (EPDM on insulation on metal deck), so the README now says that.

Added a "Status and next steps" section and a licence section (code MIT, sample models keep their own CC BY 4.0). Still open and written down there: the dimension rules have never failed on a real model, only one concrete element in all five models has a proper Qto set, no IFC4.3/Tekla/ArchiCAD test, clauses not checked against the standards themselves.
