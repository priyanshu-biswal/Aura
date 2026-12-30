"""Image loading, quality checks, routing and inference."""
import io, json, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SPECIALISTS = {"Ophthalmology": "colour", "Radiology (chest)": "gray", "Pulmonary": "gray",
               "Orthopedic": "gray", "Dermatology": "colour", "Agro (plant)": "colour",
               "Cancer signs (chest X-ray)": "gray", "Skin cancer": "colour", "Brain tumour (MRI)": "gray", "Breast imaging": "gray"}

def load(name, data):
    if len(data) > 15_000_000:
        raise ValueError("File is over 15 MB.")
    meta = {}
    if name.lower().endswith(".dcm"):
        import pydicom
        ds = pydicom.dcmread(io.BytesIO(data))
        a = ds.pixel_array.astype(float)
        if a.ndim != 2:
            raise ValueError("Only single-frame grayscale DICOM is supported.")
        a = (a - a.min()) / max(np.ptp(a), 1) * 255
        if ds.get("PhotometricInterpretation") == "MONOCHROME1":
            a = 255 - a
        img = Image.fromarray(a.astype(np.uint8)).convert("RGB")
        meta = {"Modality": str(ds.get("Modality", "unknown"))}
    else:
        img = Image.open(io.BytesIO(data))
        if img.format not in ("PNG", "JPEG"):
            raise ValueError("Use JPG, PNG or DICOM.")
        img = img.convert("RGB")
    return img, meta

def quality(img):
    g = img.convert("L")
    bright = float(np.asarray(g).mean())
    sharp = float(np.asarray(g.filter(ImageFilter.FIND_EDGES)).var())
    issues = []
    if min(img.size) < 224: issues.append("Low resolution")
    if not 35 < bright < 220: issues.append("Poor exposure")
    if sharp < 60: issues.append("Possibly blurred (heuristic)")
    return issues

def compatibility(img, meta, specialist):
    a = np.asarray(img).astype(int)
    gray = np.abs(a[..., 0] - a[..., 2]).mean() < 8
    if gray != (SPECIALISTS[specialist] == "gray"):
        return "Colour profile is unusual for this specialist."
    if meta.get("Modality") not in (None, "unknown", "CR", "DX", "MR", "MG", "US") and SPECIALISTS[specialist] == "gray":
        return f"DICOM modality is {meta['Modality']}, not a plain radiograph."

def models_for(specialist):
    registry = json.loads((ROOT / "models.json").read_text())
    return [m for m in registry if m["specialist"] == specialist and "weights" in m and (ROOT / m["weights"]).exists()]

def infer(img, model, threshold):
    from ultralytics import YOLO
    start = time.perf_counter()
    r = YOLO(ROOT / model["weights"])(img, verbose=False, conf=threshold)[0]
    if r.probs is not None:  # classification
        c = float(r.probs.top1conf)
        found = [{"label": r.names[r.probs.top1], "confidence": round(c, 3), "box": None}] if c >= threshold else []
    else:
        found = [{"label": r.names[int(b.cls)], "confidence": round(float(b.conf), 3),
                  "box": [round(v) for v in b.xyxy[0].tolist()]} for b in r.boxes]
    return {"findings": found, "model": model["name"], "version": model["version"],
            "seconds": round(time.perf_counter() - start, 2)}
