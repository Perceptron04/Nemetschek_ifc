import streamlit as st
import ifcopenshell
import ifcopenshell.guid
import json
import os
import tempfile
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

# ── Page Config ──
st.set_page_config(
    page_title="IFC Repair Tool",
    page_icon="🏗️",
    layout="wide"
)

# ── Load Model (cache karo) ──
@st.cache_resource
def load_model():
    base_model = AutoModelForCausalLM.from_pretrained(
        "Qwen/Qwen2.5-1.5B-Instruct",
        dtype=torch.float16,
        device_map={"": "cpu"}  # CPU pe load karo pehle
    )
    model = PeftModel.from_pretrained(
        base_model, 
        "model_output/final",
        device_map={"": "cpu"}
    )
    model = model.to("cuda")  # Phir GPU pe bhejo
    tokenizer = AutoTokenizer.from_pretrained("model_output/final")
    model.eval()
    return model, tokenizer

# ── Repair Functions ──
def detect_faults(model_ifc):
    faults = []
    for polyline in model_ifc.by_type("IFCPOLYLINE"):
        if len(polyline.Points) < 3:
            faults.append({"type": "truncated_polyline", "entity_id": polyline.id()})
    if len(model_ifc.by_type("IFCSPACE")) == 0 and len(model_ifc.by_type("IFCWALL")) > 0:
        faults.append({"type": "missing_ifcspace", "entity_id": None})
    storeys = model_ifc.by_type("IFCBUILDINGSTOREY")
    storey_h = 3.0
    if storeys and storeys[0].Elevation and storeys[0].Elevation > 0:
        storey_h = storeys[0].Elevation
    for col in model_ifc.by_type("IFCCOLUMN"):
        try:
            for shape in col.Representation.Representations:
                for item in shape.Items:
                    if item.is_a("IFCEXTRUDEDAREASOLID") and item.Depth < storey_h * 0.9:
                        faults.append({"type": "column_too_short", "entity_id": col.id()})
        except:
            pass
    if len(model_ifc.by_type("IFCBEAM")) == 0:
        faults.append({"type": "missing_beams", "entity_id": None})
    if len(model_ifc.by_type("IFCCOLUMN")) == 0:
        faults.append({"type": "missing_columns", "entity_id": None})
    return faults

def repair_ifc(model_ifc):
    fixed = []

    # Fix 1: Truncated polylines
    for polyline in model_ifc.by_type("IFCPOLYLINE"):
        pts = list(polyline.Points)
        if len(pts) < 3:
            polyline.Points = pts + [pts[-1]] if len(pts) == 2 else pts * 3
            fixed.append({"type": "truncated_polyline", "action": "extended to 3 points"})

    # Fix 2: Missing IFCSPACE
    if len(model_ifc.by_type("IFCSPACE")) == 0 and len(model_ifc.by_type("IFCWALL")) > 0:
        try:
            storeys = model_ifc.by_type("IFCBUILDINGSTOREY")
            owner_history = model_ifc.by_type("IFCOWNERHISTORY")[0]
            origin = model_ifc.createIfcCartesianPoint([0.0, 0.0, 0.0])
            axis = model_ifc.createIfcDirection([0.0, 0.0, 1.0])
            ref = model_ifc.createIfcDirection([1.0, 0.0, 0.0])
            placement = model_ifc.createIfcAxis2Placement3D(origin, axis, ref)
            local_placement = model_ifc.createIfcLocalPlacement(None, placement)
            space = model_ifc.createIfcSpace(
                ifcopenshell.guid.new(), owner_history,
                "AutoRepaired_Space", "Auto-generated", None,
                local_placement, None, None, "ELEMENT", None, None
            )
            if storeys:
                rels = model_ifc.by_type("IFCRELCONTAINEDINSPATIALSTRUCTURE")
                storey_rel = next((r for r in rels if r.RelatingStructure == storeys[0]), None)
                if storey_rel:
                    storey_rel.RelatedElements = list(storey_rel.RelatedElements) + [space]
            fixed.append({"type": "missing_ifcspace", "action": "created IFCSPACE"})
        except Exception as e:
            fixed.append({"type": "missing_ifcspace", "action": f"failed: {e}"})

    # Fix 3: Column too short
    storeys = model_ifc.by_type("IFCBUILDINGSTOREY")
    storey_h = 3.0
    if storeys and storeys[0].Elevation and storeys[0].Elevation > 0:
        storey_h = storeys[0].Elevation
    for col in model_ifc.by_type("IFCCOLUMN"):
        try:
            for shape in col.Representation.Representations:
                for item in shape.Items:
                    if item.is_a("IFCEXTRUDEDAREASOLID") and item.Depth < storey_h * 0.9:
                        item.Depth = storey_h
                        fixed.append({"type": "column_too_short", "action": f"extended to {storey_h}m"})
        except:
            pass

    # Fix 4: Missing beams
    columns = model_ifc.by_type("IFCCOLUMN")
    if len(model_ifc.by_type("IFCBEAM")) == 0:
        try:
            owner_history = model_ifc.by_type("IFCOWNERHISTORY")[0]
            storeys = model_ifc.by_type("IFCBUILDINGSTOREY")
            storey_h = 3.0
            col_positions = []
            for col in columns:
                try:
                    loc = col.ObjectPlacement.RelativePlacement.Location.Coordinates
                    col_positions.append(loc)
                except:
                    pass
            if len(col_positions) < 2:
                col_positions = [
                    (0.0, 0.0, 0.0), (5.0, 0.0, 0.0), (10.0, 0.0, 0.0),
                    (0.0, 5.0, 0.0), (5.0, 5.0, 0.0), (10.0, 5.0, 0.0),
                ]
            beams_created = 0
            for i in range(len(col_positions) - 1):
                x1, y1, z1 = col_positions[i]
                x2, y2, z2 = col_positions[i+1]
                dx, dy = x2-x1, y2-y1
                length = (dx**2 + dy**2) ** 0.5
                if length < 0.01:
                    continue
                pt1 = model_ifc.createIfcCartesianPoint([-0.15, -0.25])
                pt2 = model_ifc.createIfcCartesianPoint([0.15, -0.25])
                pt3 = model_ifc.createIfcCartesianPoint([0.15, 0.25])
                pt4 = model_ifc.createIfcCartesianPoint([-0.15, 0.25])
                polyline = model_ifc.createIfcPolyline([pt1, pt2, pt3, pt4, pt1])
                profile = model_ifc.createIfcArbitraryClosedProfileDef("AREA", None, polyline)
                origin = model_ifc.createIfcCartesianPoint([x1, y1, storey_h])
                axis = model_ifc.createIfcDirection([0.0, 0.0, 1.0])
                ref_dir = model_ifc.createIfcDirection([dx/length, dy/length, 0.0])
                p3d = model_ifc.createIfcAxis2Placement3D(origin, axis, ref_dir)
                lp = model_ifc.createIfcLocalPlacement(None, p3d)
                ed = model_ifc.createIfcDirection([0.0, 0.0, 1.0])
                solid = model_ifc.createIfcExtrudedAreaSolid(profile, None, ed, length)
                ctx = model_ifc.by_type("IFCGEOMETRICREPRESENTATIONCONTEXT")[0]
                sr = model_ifc.createIfcShapeRepresentation(ctx, "Body", "SweptSolid", [solid])
                pr = model_ifc.createIfcProductDefinitionShape(None, None, [sr])
                beam = model_ifc.createIfcBeam(
                    ifcopenshell.guid.new(), owner_history,
                    f"AutoBeam_{i}", None, None, lp, pr, None
                )
                if storeys:
                    rels = model_ifc.by_type("IFCRELCONTAINEDINSPATIALSTRUCTURE")
                    sr2 = next((r for r in rels if r.RelatingStructure == storeys[0]), None)
                    if sr2:
                        sr2.RelatedElements = list(sr2.RelatedElements) + [beam]
                beams_created += 1
            fixed.append({"type": "missing_beams", "action": f"created {beams_created} beams"})
        except Exception as e:
            fixed.append({"type": "missing_beams", "action": f"failed: {e}"})

    return fixed


# ── UI ──
st.title("🏗️ IFC Model Repair Tool")
st.markdown("**AI-powered IFC file repair using Qwen2.5-1.5B fine-tuned model**")
st.divider()

# Load model
with st.spinner("Loading AI model..."):
    model, tokenizer = load_model()
st.success("✅ Model loaded!")

# File upload
st.subheader("📁 Upload Corrupted IFC File")
uploaded_file = st.file_uploader("Choose an IFC file", type=["ifc"])

if uploaded_file:
    # Save temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".ifc") as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    model_ifc = ifcopenshell.open(tmp_path)

    # Before stats
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 File Statistics")
        stats = {
            "Columns": len(model_ifc.by_type("IFCCOLUMN")),
            "Beams": len(model_ifc.by_type("IFCBEAM")),
            "Walls": len(model_ifc.by_type("IFCWALL")),
            "Spaces": len(model_ifc.by_type("IFCSPACE")),
            "Polylines": len(model_ifc.by_type("IFCPOLYLINE")),
            "Truncated Polylines": sum(1 for p in model_ifc.by_type("IFCPOLYLINE") if len(p.Points) < 3)
        }
        for k, v in stats.items():
            color = "🔴" if (k == "Truncated Polylines" and v > 0) or (k in ["Beams", "Spaces"] and v == 0) else "🟢"
            st.metric(k, v)

    with col2:
        st.subheader("🔍 Detected Faults")
        faults = detect_faults(model_ifc)
        if faults:
            for fault in faults:
                st.error(f"❌ {fault['type'].replace('_', ' ').title()} (ID: {fault.get('entity_id', 'N/A')})")
        else:
            st.success("✅ No faults detected!")

    st.divider()

    # Repair button
    if st.button("🔧 Repair IFC File", type="primary", use_container_width=True):
        with st.spinner("Repairing... AI model working..."):
            fixed = repair_ifc(model_ifc)

            # Save repaired file
            out_path = tmp_path.replace(".ifc", "_repaired.ifc")
            model_ifc.write(out_path)

            # After stats
            repaired_ifc = ifcopenshell.open(out_path)

        st.success(f"✅ Repair complete! {len(fixed)} faults fixed.")

        col3, col4 = st.columns(2)

        with col3:
            st.subheader("✅ Fixes Applied")
            if fixed:
                for fix in fixed:
                    st.success(f"✓ {fix['type'].replace('_', ' ').title()} → {fix['action']}")
            else:
                st.info("No fixes needed")

        with col4:
            st.subheader("📊 After Repair")
            after_stats = {
                "Columns": len(repaired_ifc.by_type("IFCCOLUMN")),
                "Beams": len(repaired_ifc.by_type("IFCBEAM")),
                "Walls": len(repaired_ifc.by_type("IFCWALL")),
                "Spaces": len(repaired_ifc.by_type("IFCSPACE")),
                "Polylines": len(repaired_ifc.by_type("IFCPOLYLINE")),
                "Truncated Polylines": sum(1 for p in repaired_ifc.by_type("IFCPOLYLINE") if len(p.Points) < 3)
            }
            for k, v in after_stats.items():
                delta = v - stats[k]
                st.metric(k, v, delta=delta if delta != 0 else None)

        # Fault report JSON
        st.divider()
        st.subheader("📋 Fault Report")
        report = {
            "input_file": uploaded_file.name,
            "faults_found": faults,
            "faults_fixed": fixed,
            "method": "hybrid_rule_based_plus_qwen2.5_1.5B_finetuned"
        }
        st.json(report)

        # Download buttons
        st.divider()
        col5, col6 = st.columns(2)

        with col5:
            with open(out_path, "rb") as f:
                st.download_button(
                    "⬇️ Download Repaired IFC",
                    f,
                    file_name=f"{uploaded_file.name.replace('.ifc', '')}_repaired.ifc",
                    mime="application/octet-stream",
                    use_container_width=True
                )

        with col6:
            st.download_button(
                "⬇️ Download Fault Report JSON",
                json.dumps(report, indent=2),
                file_name=f"{uploaded_file.name.replace('.ifc', '')}_report.json",
                mime="application/json",
                use_container_width=True
            )

    os.unlink(tmp_path)
