import ifcopenshell
import ifcopenshell.guid
import json
import os
import random
import shutil

random.seed(42)

def inject_faults(input_path, output_path):
    model = ifcopenshell.open(input_path)
    faults_injected = []

    # FAULT 1: Polylines truncate karo
    polylines = model.by_type("IFCPOLYLINE")
    for polyline in polylines:
        if random.random() < 0.4:
            pts = list(polyline.Points)
            if len(pts) >= 3:
                polyline.Points = pts[:2]
                faults_injected.append({
                    "type": "truncated_polyline",
                    "entity_id": polyline.id()
                })

    # FAULT 2: IFCSPACE delete karo
    spaces = model.by_type("IFCSPACE")
    if spaces and random.random() < 0.5:
        try:
            model.remove(spaces[0])
            faults_injected.append({
                "type": "missing_ifcspace",
                "entity_id": spaces[0].id()
            })
        except:
            pass

    # FAULT 3: Column height kam karo
    storeys = model.by_type("IFCBUILDINGSTOREY")
    storey_h = 3.0
    if storeys and storeys[0].Elevation and storeys[0].Elevation > 0:
        storey_h = storeys[0].Elevation

    for col in model.by_type("IFCCOLUMN"):
        if random.random() < 0.3:
            try:
                for shape in col.Representation.Representations:
                    for item in shape.Items:
                        if item.is_a("IFCEXTRUDEDAREASOLID"):
                            item.Depth = item.Depth * 0.6
                            faults_injected.append({
                                "type": "column_too_short",
                                "entity_id": col.id()
                            })
            except:
                pass

    model.write(output_path)
    return faults_injected


# Saari IFC files collect karo
all_clean_files = []

# Sample files
sample_dir = r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2"
for f in os.listdir(sample_dir):
    if f.endswith(".ifc"):
        all_clean_files.append(os.path.join(sample_dir, f))

# Extra downloaded files
extra_dir = r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\extra_ifc_files"
for f in os.listdir(extra_dir):
    if f.endswith(".ifc"):
        all_clean_files.append(os.path.join(extra_dir, f))

print(f"Total clean files found: {len(all_clean_files)}")

os.makedirs("dataset/clean", exist_ok=True)
os.makedirs("dataset/corrupted", exist_ok=True)
os.makedirs("dataset/fault_labels", exist_ok=True)

pair_count = 0
failed = 0

for clean_path in all_clean_files:
    filename = os.path.basename(clean_path).replace(" ", "_").replace(".ifc", "")
    clean_dest = f"dataset/clean/{filename}.ifc"

    try:
        shutil.copy(clean_path, clean_dest)

        # Har file se 5 corrupted versions
        for i in range(5):
            corrupted_path = f"dataset/corrupted/{filename}_v{i}.ifc"
            label_path = f"dataset/fault_labels/{filename}_v{i}.json"

            faults = inject_faults(clean_path, corrupted_path)

            with open(label_path, "w") as f:
                json.dump({
                    "clean_file": clean_dest,
                    "corrupted_file": corrupted_path,
                    "faults": faults
                }, f, indent=2)

            pair_count += 1
            print(f"  Pair {pair_count}: {filename}_v{i} — {len(faults)} faults")

    except Exception as e:
        print(f"  SKIP {filename}: {e}")
        failed += 1

print(f"\nTotal pairs generated: {pair_count}")
print(f"Failed/skipped: {failed}")
print("Dataset ready!")
