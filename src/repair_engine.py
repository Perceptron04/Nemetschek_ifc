import ifcopenshell
import ifcopenshell.api
import ifcopenshell.guid
import json
import os

def repair_ifc(input_path, output_path):
    model = ifcopenshell.open(input_path)
    fault_report = {
        "input_file": os.path.basename(input_path),
        "faults_found": [],
        "faults_fixed": []
    }

    # ── FIX 1: Truncated polylines ──
    for polyline in model.by_type("IFCPOLYLINE"):
        pts = list(polyline.Points)
        if len(pts) < 3:
            fault_report["faults_found"].append({
                "type": "truncated_polyline",
                "entity_id": polyline.id(),
                "points_found": len(pts)
            })
            if len(pts) == 2:
                polyline.Points = pts + [pts[-1]]
                fault_report["faults_fixed"].append({
                    "type": "truncated_polyline",
                    "entity_id": polyline.id(),
                    "action": "extended to 3 points"
                })
            elif len(pts) == 1:
                polyline.Points = pts * 3
                fault_report["faults_fixed"].append({
                    "type": "truncated_polyline",
                    "entity_id": polyline.id(),
                    "action": "extended to 3 points"
                })

    # ── FIX 2: Missing IFCSPACE (IFC2X3 compatible) ──
    spaces = model.by_type("IFCSPACE")
    if len(spaces) == 0:
        fault_report["faults_found"].append({
            "type": "missing_ifcspace",
            "entity_id": None
        })
        try:
            storeys = model.by_type("IFCBUILDINGSTOREY")
            owner_history = model.by_type("IFCOWNERHISTORY")[0]

            # Create a basic placement
            origin = model.createIfcCartesianPoint([0.0, 0.0, 0.0])
            axis = model.createIfcDirection([0.0, 0.0, 1.0])
            ref = model.createIfcDirection([1.0, 0.0, 0.0])
            placement_2d = model.createIfcAxis2Placement3D(origin, axis, ref)
            local_placement = model.createIfcLocalPlacement(None, placement_2d)

            # Create IFCSPACE
            space = model.createIfcSpace(
                ifcopenshell.guid.new(),  # GlobalId
                owner_history,            # OwnerHistory
                "AutoRepaired_Space",     # Name
                "Auto-generated space",   # Description
                None,                     # ObjectType
                local_placement,          # ObjectPlacement
                None,                     # Representation
                None,                     # LongName
                "ELEMENT",                # CompositionType
                None,                     # InteriorOrExteriorSpace (optional)
                None                      # ElevationWithFlooring (optional)
            )

            # Link space to storey
            if storeys:
                existing_rels = model.by_type("IFCRELCONTAINEDINSPATIALSTRUCTURE")
                storey_rel = None
                for rel in existing_rels:
                    if rel.RelatingStructure == storeys[0]:
                        storey_rel = rel
                        break

                if storey_rel:
                    current = list(storey_rel.RelatedElements)
                    storey_rel.RelatedElements = current + [space]
                else:
                    model.createIfcRelContainedInSpatialStructure(
                        ifcopenshell.guid.new(),
                        owner_history,
                        "Space container",
                        None,
                        [space],
                        storeys[0]
                    )

            fault_report["faults_fixed"].append({
                "type": "missing_ifcspace",
                "action": "created default IFCSPACE in storey"
            })
        except Exception as e:
            fault_report["faults_fixed"].append({
                "type": "missing_ifcspace",
                "action": f"failed: {str(e)}"
            })

    # ── FIX 3: Column too short ──
    storeys = model.by_type("IFCBUILDINGSTOREY")
    storey_height = 3.0
    if storeys:
        elev = storeys[0].Elevation
        if elev and elev > 0:
            storey_height = elev

    for col in model.by_type("IFCCOLUMN"):
        try:
            rep = col.Representation
            if rep:
                for shape in rep.Representations:
                    for item in shape.Items:
                        if item.is_a("IFCEXTRUDEDAREASOLID"):
                            depth = item.Depth
                            if depth < storey_height * 0.9:
                                fault_report["faults_found"].append({
                                    "type": "column_too_short",
                                    "entity_id": col.id(),
                                    "column_height": depth,
                                    "storey_height": storey_height
                                })
                                item.Depth = storey_height
                                fault_report["faults_fixed"].append({
                                    "type": "column_too_short",
                                    "entity_id": col.id(),
                                    "action": f"extended to {storey_height}m"
                                })
        except:
            pass

    model.write(output_path)
    return fault_report


# ── Run on all 3 sample files ──
samples = [
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\IFC model .ifc",
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\IFC corner beam intersection.ifc",
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\IFC corner column shorter.ifc",
]

os.makedirs("repaired_output", exist_ok=True)

for path in samples:
    filename = os.path.basename(path).replace(" ", "_").replace(".ifc", "")
    out_ifc = f"repaired_output/{filename}_repaired.ifc"
    out_json = f"repaired_output/{filename}_fault_report.json"

    report = repair_ifc(path, out_ifc)

    with open(out_json, "w") as f:
        json.dump(report, f, indent=2)

    print(f"\n{filename}")
    print(f"  Faults found: {len(report['faults_found'])}")
    print(f"  Faults fixed: {len(report['faults_fixed'])}")
    print(f"  Saved: {out_ifc}")

print("\nAll done!")
