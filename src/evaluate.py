import ifcopenshell
import json
import os

def evaluate_repair(original_path, repaired_path):
    original = ifcopenshell.open(original_path)
    repaired = ifcopenshell.open(repaired_path)
    
    scores = {}
    
    # 1. Schema validity — file open ho gayi = valid
    scores["schema_valid"] = True
    
    # 2. Entity counts comparison
    entity_types = ["IFCCOLUMN", "IFCBEAM", "IFCWALL", "IFCSLAB", "IFCSPACE", "IFCPOLYLINE"]
    entity_score = []
    
    print(f"\n{'='*50}")
    print(f"Original: {os.path.basename(original_path)}")
    print(f"Repaired: {os.path.basename(repaired_path)}")
    print(f"\n{'Entity':<30} {'Original':>10} {'Repaired':>10} {'Status':>10}")
    print("-"*60)
    
    for etype in entity_types:
        orig_count = len(original.by_type(etype))
        rep_count  = len(repaired.by_type(etype))
        
        if orig_count == 0 and rep_count == 0:
            status = "N/A"
            entity_score.append(1.0)
        elif rep_count >= orig_count:
            status = "✓ BETTER/SAME"
            entity_score.append(1.0)
        else:
            ratio = rep_count / orig_count if orig_count > 0 else 0
            status = f"✗ {ratio:.0%}"
            entity_score.append(ratio)
        
        print(f"{etype:<30} {orig_count:>10} {rep_count:>10} {status:>10}")
    
    # 3. Truncated polylines check
    orig_truncated = sum(1 for p in original.by_type("IFCPOLYLINE") if len(p.Points) < 3)
    rep_truncated  = sum(1 for p in repaired.by_type("IFCPOLYLINE") if len(p.Points) < 3)
    
    print(f"\nTruncated polylines: {orig_truncated} → {rep_truncated}")
    if rep_truncated < orig_truncated:
        poly_score = 1.0
        print("  ✓ Polylines improved!")
    elif rep_truncated == orig_truncated:
        poly_score = 0.5
        print("  ~ No change")
    else:
        poly_score = 0.0
        print("  ✗ Got worse")
    
    # 4. IFCSPACE check
    orig_spaces = len(original.by_type("IFCSPACE"))
    rep_spaces  = len(repaired.by_type("IFCSPACE"))
    space_score = 1.0 if rep_spaces >= orig_spaces else 0.0
    print(f"\nIFCSPACE: {orig_spaces} → {rep_spaces} {'✓' if space_score == 1.0 else '✗'}")
    
    # 5. Overall score
    avg_entity = sum(entity_score) / len(entity_score)
    overall = (avg_entity * 0.4 + poly_score * 0.3 + space_score * 0.3) * 100
    
    print(f"\n{'='*50}")
    print(f"Entity Recovery Score:    {avg_entity*100:.1f}%")
    print(f"Polyline Repair Score:    {poly_score*100:.1f}%")
    print(f"Spatial Score:            {space_score*100:.1f}%")
    print(f"Schema Valid:             {'YES' if scores['schema_valid'] else 'NO'}")
    print(f"\n>>> OVERALL SCORE: {overall:.1f}% <<<")
    
    return overall


# Sample files se evaluate karo (inki clean version hamare paas hai)
pairs = [
    (
        r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\IFC model .ifc",
        r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\IFC model .ifc",
    ),
]

# Test repaired files evaluate karo
test_pairs = [
    (
        r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\test_problems\corrupted_ifc\tp_0501.ifc",
        r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\final_submission\tp_0501_repaired.ifc",
    ),
    (
        r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\test_problems\corrupted_ifc\tp_0502.ifc",
        r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\final_submission\tp_0502_repaired.ifc",
    ),
    (
        r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\test_problems\corrupted_ifc\tp_0503.ifc",
        r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\final_submission\tp_0503_repaired.ifc",
    ),
]

print("Evaluating repaired test files vs corrupted (best we can without ground truth):")
scores = []
for orig, rep in test_pairs:
    score = evaluate_repair(orig, rep)
    scores.append(score)

print(f"\n{'='*50}")
print(f"AVERAGE SCORE: {sum(scores)/len(scores):.1f}%")
