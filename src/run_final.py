import ifcopenshell
import ifcopenshell.guid
import json
import os
from src.repair_engine import repair_ifc

# Test files
test_files = [
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\test_problems\corrupted_ifc\tp_0501.ifc",
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\test_problems\corrupted_ifc\tp_0502.ifc",
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\test_problems\corrupted_ifc\tp_0503.ifc",
]

os.makedirs("final_submission", exist_ok=True)

for path in test_files:
    filename = os.path.basename(path).replace(".ifc", "")
    out_ifc  = f"final_submission/{filename}_repaired.ifc"
    out_json = f"final_submission/{filename}_fault_report.json"

    report = repair_ifc(path, out_ifc)

    with open(out_json, "w") as f:
        json.dump(report, f, indent=2)

    print(f"\n{filename}")
    print(f"  Faults found: {len(report['faults_found'])}")
    print(f"  Faults fixed: {len(report['faults_fixed'])}")
    print(f"  Saved: {out_ifc}")

print("\nSubmission ready!")
