import ifcopenshell
import json
import os
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from src.generate_dataset import inject_faults
from src.inference import repair_ifc_hybrid

# ── Step 1: Clean files se corrupted versions banao ──
sample_files = [
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\IFC model .ifc",
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\IFC corner beam intersection.ifc",
    r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\IFC corner column shorter.ifc",
]

os.makedirs("eval_temp", exist_ok=True)

# Fault types jo hum track karenge
FAULT_TYPES = [
    "truncated_polyline",
    "missing_ifcspace",
    "column_too_short",
    "missing_beams",
    "missing_columns"
]

# Confusion matrix values
TP = {f: 0 for f in FAULT_TYPES}  # Fault tha, detect + fix kiya
FP = {f: 0 for f in FAULT_TYPES}  # Fault nahi tha, phir bhi fix kiya
FN = {f: 0 for f in FAULT_TYPES}  # Fault tha, fix nahi kiya
TN = {f: 0 for f in FAULT_TYPES}  # Fault nahi tha, sahi choda

print("Generating test cases and evaluating...")

for idx, clean_path in enumerate(sample_files):
    filename = os.path.basename(clean_path).replace(" ", "_").replace(".ifc", "")

    for version in range(5):
        corrupted_path = f"eval_temp/{filename}_v{version}_corrupted.ifc"
        repaired_path  = f"eval_temp/{filename}_v{version}_repaired.ifc"
        label_path     = f"eval_temp/{filename}_v{version}_label.json"

        # Corrupt karo aur label save karo
        injected_faults = inject_faults(clean_path, corrupted_path)
        injected_types = set(f["type"] for f in injected_faults)

        with open(label_path, "w") as f:
            json.dump({"faults": injected_faults}, f)

        # Repair karo
        report = repair_ifc_hybrid(corrupted_path, repaired_path)
        fixed_types = set(f["type"] for f in report["faults_fixed"])

        # Compare karo
        for fault_type in FAULT_TYPES:
            was_injected = fault_type in injected_types
            was_fixed    = fault_type in fixed_types

            if was_injected and was_fixed:
                TP[fault_type] += 1
            elif was_injected and not was_fixed:
                FN[fault_type] += 1
            elif not was_injected and was_fixed:
                FP[fault_type] += 1
            else:
                TN[fault_type] += 1

        print(f"  Done: {filename}_v{version} | Injected: {injected_types} | Fixed: {fixed_types}")

# ── Step 2: Metrics calculate karo ──
print("\n" + "="*60)
print(f"{'Fault Type':<25} {'TP':>5} {'FP':>5} {'FN':>5} {'TN':>5} {'Precision':>10} {'Recall':>8} {'F1':>6}")
print("-"*60)

precisions, recalls, f1s = [], [], []

for fault_type in FAULT_TYPES:
    tp = TP[fault_type]
    fp = FP[fault_type]
    fn = FN[fault_type]
    tn = TN[fault_type]

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall    = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1        = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0

    precisions.append(precision)
    recalls.append(recall)
    f1s.append(f1)

    print(f"{fault_type:<25} {tp:>5} {fp:>5} {fn:>5} {tn:>5} {precision*100:>9.1f}% {recall*100:>7.1f}% {f1*100:>5.1f}%")

print("-"*60)
print(f"{'AVERAGE':<25} {'':>5} {'':>5} {'':>5} {'':>5} {np.mean(precisions)*100:>9.1f}% {np.mean(recalls)*100:>7.1f}% {np.mean(f1s)*100:>5.1f}%")

# ── Step 3: Confusion Matrix plot karo ──
fig, axes = plt.subplots(1, len(FAULT_TYPES), figsize=(20, 4))
fig.suptitle("Confusion Matrix per Fault Type — IFC Repair Model", fontsize=14, fontweight='bold')

for i, fault_type in enumerate(FAULT_TYPES):
    cm = np.array([
        [TP[fault_type], FP[fault_type]],
        [FN[fault_type], TN[fault_type]]
    ])

    sns.heatmap(
        cm,
        annot=True,
        fmt='d',
        cmap='Blues',
        ax=axes[i],
        xticklabels=["Fixed", "Not Fixed"],
        yticklabels=["Had Fault", "No Fault"],
        cbar=False
    )
    axes[i].set_title(fault_type.replace("_", "\n"), fontsize=9)
    axes[i].set_xlabel("Predicted")
    axes[i].set_ylabel("Actual")

plt.tight_layout()
plt.savefig("confusion_matrix.png", dpi=150, bbox_inches='tight')
plt.show()
print("\nSaved: confusion_matrix.png")
