"""Live member probe against running Solid Edge 2026 (raw pywin32, no MCP)."""
import os
import tempfile
import win32com.client as wc

app = wc.Dispatch("SolidEdge.Application")
app.Visible = False
print(f"Version={app.Version}  Caption={app.Caption!r}")

results = []


def check(label, obj, names):
    if obj is None:
        print(f"  SKIP     {label} (no object)")
        return
    for n in names:
        try:
            ok = hasattr(obj, n)
            status = "OK      " if ok else "MISSING "
        except Exception as e:
            ok, status = None, f"ERROR   ({type(e).__name__})"
        results.append((label, n, bool(ok)))
        print(f"  {status} {label}.{n}")


part = app.Documents.Add("SolidEdge.PartDocument")
draft = app.Documents.Add("SolidEdge.DraftDocument")
asm = app.Documents.Add("SolidEdge.AssemblyDocument")

# --- Models collection methods (upstream thin-wall + body paths)
check("Models", part.Models, [
    "AddExtrudedProtrusionWithThinWall", "AddRevolvedProtrusionWithThinWall",
    "AddLoftedProtrusionWithThinWall", "AddSweptProtrusionWithThinWall",
    "AddFiniteBaseHelixWithThinWall", "AddFiniteBaseHelixSyncWithThinWall",
    "AddBodyFeature", "AddCopiedPart", "AddCopiedPartEx",
    "AddBody", "AddByConstruction",
])

# --- RefPlanes
check("RefPlanes", part.RefPlanes, ["AddMidPlane", "AddParallelByDistance"])

# --- real body so Model-level collections exist
plane = part.RefPlanes.Item(3)
try:
    part.Models.AddBoxByTwoPoints(0, 0, 0, 0.1, 0.1, 0, 0, 0.05, plane, 2, False, None, 0)
    model = part.Models.Item(1)
    print(f"  (box created; Models count={part.Models.Count})")
except Exception as e:
    model = None
    print(f"  box failed: {e}")

check("Model", model, [
    "ExtrudedProtrusions", "HelixProtrusions", "LoftedProtrusions",
    "SweptProtrusions", "RevolvedProtrusions", "Thinwalls", "ThinWalls",
])
check("Model.HelixProtrusions", getattr(model, "HelixProtrusions", None), [
    "AddFromToWithThinWall", "AddFromToSyncWithThinWall",
    "AddFiniteWithThinWall", "AddFiniteSyncWithThinWall",
])
try:
    feat = model.ExtrudedProtrusions.Item(1)
except Exception as e:
    feat = None
    print(f"  extruded feature read failed: {e}")
check("ExtrudedProtrusion", feat, [
    "GetThinWallOptions", "SetThinWallOptions",
    "ConvertToCutout", "ConvertToCutoutAllowed", "ConvertToProtrusionAllowed",
])
if feat is not None:
    try:
        print(f"  GetThinWallOptions() -> {feat.GetThinWallOptions()!r}")
    except Exception as e:
        print(f"  GetThinWallOptions() call failed: {e}")

# --- draft views container
sheet = draft.ActiveSheet
views = None
for cand in (getattr(sheet, "DrawingViews", None), getattr(draft, "DrawingViews", None)):
    if cand is not None:
        views = cand
        break
check("DrawingViews", views, [
    "AddPartView", "AddPartViewByConfiguration", "AddSheetMetalViewByConfiguration",
])
if views is not None and feat is not None:
    try:
        # does DrawingViews.AddPartViewByConfiguration work? needs a saved part
        pass
    except Exception:
        pass

# --- assembly / occurrence
check("AssemblyDoc", asm, ["GetSuppressedComponents"])
tmp_par = os.path.join(tempfile.gettempdir(), "probe2026_part.par")
try:
    if os.path.exists(tmp_par):
        os.remove(tmp_par)
    part.SaveAs(tmp_par)
    occ = asm.Occurrences.AddByFilename(tmp_par)
    check("Occurrence", occ, [
        "IsSuppressed", "Suppressed", "Status", "GetRangeBox",
        "AddSuppressionVariable", "HasSuppressionVariable",
    ])
    sc = asm.GetSuppressedComponents(0)
    print(f"  GetSuppressedComponents(0) -> {sc if sc is None else [type(x).__name__ for x in sc] if hasattr(sc, '__iter__') else sc!r}")
except Exception as e:
    print(f"  occurrence probe failed: {e}")

print("\n=== SUMMARY ===")
missing = [f"{l}.{n}" for l, n, ok in results if not ok]
print(f"{len(results) - len(missing)} present / {len(missing)} missing")
for m in missing:
    print(f"  MISSING: {m}")

for d in list(app.Documents):
    try:
        d.Close(False)
    except Exception:
        pass
print("done")
