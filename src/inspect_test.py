import ifcopenshell

test_files = [
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\test_problems\corrupted_ifc\tp_0501.ifc",
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\test_problems\corrupted_ifc\tp_0502.ifc",
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\test_problems\corrupted_ifc\tp_0503.ifc",
]

for path in test_files:
    model = ifcopenshell.open(path)
    filename = path.split("\\")[-1]
    print(f"\n{'='*40}")
    print(f"File: {filename}")
    print(f"  Columns:   {len(model.by_type('IFCCOLUMN'))}")
    print(f"  Beams:     {len(model.by_type('IFCBEAM'))}")
    print(f"  Walls:     {len(model.by_type('IFCWALL'))}")
    print(f"  Slabs:     {len(model.by_type('IFCSLAB'))}")
    print(f"  Spaces:    {len(model.by_type('IFCSPACE'))}")
    print(f"  Polylines: {len(model.by_type('IFCPOLYLINE'))}")
    print(f"  Storeys:   {len(model.by_type('IFCBUILDINGSTOREY'))}")

    # Polyline point counts
    short_polylines = []
    for p in model.by_type("IFCPOLYLINE"):
        if len(p.Points) < 3:
            short_polylines.append(len(p.Points))
    print(f"  Truncated polylines: {len(short_polylines)}")
    if short_polylines:
        print(f"  Point counts: {short_polylines[:5]}...")

    # Storey elevation
    for s in model.by_type("IFCBUILDINGSTOREY"):
        print(f"  Storey elevation: {s.Elevation}")

    # Column depths
    depths = []
    for col in model.by_type("IFCCOLUMN"):
        try:
            for shape in col.Representation.Representations:
                for item in shape.Items:
                    if item.is_a("IFCEXTRUDEDAREASOLID"):
                        depths.append(item.Depth)
        except:
            pass
    if depths:
        print(f"  Column depths: min={min(depths):.2f}, max={max(depths):.2f}")
