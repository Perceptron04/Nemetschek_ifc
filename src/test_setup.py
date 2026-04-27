import ifcopenshell

ifc_path = r"C:\Users\SAGAR\OneDrive\Desktop\ifc_repair\sample_hackathon_dataset_2\IFC model .ifc"

model = ifcopenshell.open(ifc_path)

print("ifcopenshell:", ifcopenshell.version)
print("Columns:", len(model.by_type("IFCCOLUMN")))
print("Beams:", len(model.by_type("IFCBEAM")))
print("Polylines:", len(model.by_type("IFCPOLYLINE")))
print("Spaces:", len(model.by_type("IFCSPACE")))
print("\nSetup successful!")
