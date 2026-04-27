import ifcopenshell
import json

def detect_faults(ifc_path):
    model = ifcopenshell.open(ifc_path)
    faults = []

    # FAULT 1: Truncated polylines (less than 3 points)
    for polyline in model.by_type("IFCPOLYLINE"):
        pts = polyline.Points
        if len(pts) < 3:
            faults.append({
                "type": "truncated_polyline",
                "entity_id": polyline.id(),
                "points_found": len(pts)
            })

    # FAULT 2: Missing IFCSPACE
    spaces = model.by_type("IFCSPACE")
    if len(spaces) == 0:
        faults.append({
            "type": "missing_ifcspace",
            "entity_id": None,
            "detail": "No IFCSPACE entities found in model"
        })

    # FAULT 3: Column height shorter than storey height
    storeys = model.by_type("IFCBUILDINGSTOREY")
    storey_height = 3.0  # default
    if storeys:
        elev = storeys[0].Elevation
        if elev and elev > 0:
            storey_height = elev

    for col in model.by_type("IFCCOLUMN"):
        try:
            placement = col.ObjectPlacement
            rep = col.Representation
            if rep:
                for shape in rep.Representations:
                    for item in shape.Items:
                        if item.is_a("IFCEXTRUDEDAREASOLID"):
                            depth = item.Depth
                            if depth < storey_height * 0.9:
                                faults.append({
                                    "type": "column_too_short",
                                    "entity_id": col.id(),
                                    "column_height": depth,
                                    "storey_height": storey_height
                                })
        except:
            pass

    return faults, model


# Test on all 3 sample files
sample_files = [
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\IFC model .ifc",
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\IFC corner beam intersection.ifc",
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\IFC corner column shorter.ifc",
]

for path in sample_files:
    print(f"\n{'='*50}")
    print(f"File: {path.split(chr(92))[-1]}")
    faults, _ = detect_faults(path)
    print(f"Total faults found: {len(faults)}")
    for f in faults:
        print(f"  - {f['type']} (id: {f.get('entity_id', 'N/A')})")
