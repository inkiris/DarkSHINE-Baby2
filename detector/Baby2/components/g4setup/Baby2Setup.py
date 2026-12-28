"""Single-plane Baby-2 layout draft. Distances in µm. No source selected."""

# Keep the RASER signal slot case-sensitive. Add any passive layers in beam order.
# Choose the source only after its type and geometry are known. For a beam,
# fill the optional beam/Baby2Beam component before setting its name here.
G4SETUP = {
    "name": "Baby2Setup",
    "geant4_model": "device",
    "materials": {},
    "objects": {},
    "source": {"name": None},
    "along_beam": [
        "source",
        {"gap": None},
        {"slot": "Device"},
    ],
    "world": None,
    "maxstep": None,
}
