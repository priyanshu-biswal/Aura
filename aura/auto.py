"""Built-in models: pretrained chest X-ray and plant CNNs, with Gemini vision for everything."""
import base64, io, json, time
from functools import lru_cache
import numpy as np
import streamlit as st
from aura import llm, vision

PLANT = "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification"
XRAY = {"kind": "xray", "name": "TorchXRayVision DenseNet121", "version": "densenet121-res224-all",
        "note": "Research model for frontal chest X-rays only. Scores are not disease probabilities."}
LEAF = {"kind": "plant", "name": "MobileNetV2 PlantVillage", "version": "Hugging Face",
        "note": "38 crop/disease classes from single-leaf photos. Other crops or field scenes can be mislabelled. No pest detection."}
GEMINI = {"kind": "gemini", "name": f"{llm.NAME} visual review (not a validated diagnostic model)",
          "version": llm.VISION,
          "note": "General-purpose AI. Observations and boxes are approximate and unvalidated."}

def models_for(specialist):
    built = {"Radiology (chest)": [XRAY, PNEUMONIA], "Pulmonary": [PNEUMONIA, XRAY],
             "Orthopedic": [FRACTURE], "Breast imaging": [BREAST], "Ophthalmology": [RETINA], "Dermatology": [SKIN], "Agro (plant)": [LEAF],
             "Cancer signs (chest X-ray)": [XRAY], "Skin cancer": [SKIN], "Brain tumour (MRI)": [BRAIN]}.get(specialist, [])
    rf = st.session_state.get("rf_id", "").strip()
    if rf:
        built = built + [{"kind": "roboflow", "repo": rf, "name": f"Roboflow: {rf}", "version": rf.split("/")[-1],
                          "note": "Your chosen Roboflow model. Check its dataset and metrics before trusting it."}]
    return built + vision.models_for(specialist) + [GEMINI]

SKIN = {"kind": "hf", "repo": "Anwarkh1/Skin_Cancer-Image_Classification", "name": "ViT skin lesion classifier", "version": "Hugging Face",
        "note": "For close-up dermatoscope images. Ordinary phone photos are unreliable. Cannot confirm or rule out cancer."}
BRAIN = {"kind": "hf", "repo": "Devarshi/Brain_Tumor_Classification", "name": "Swin brain MRI classifier", "version": "Hugging Face",
         "note": "For single brain MRI slices. Other images are still forced into a class. Cannot confirm or rule out a tumour."}

def _card(repo, name, note):
    return {"kind": "hf", "repo": repo, "name": name, "version": "Hugging Face", "note": note + " Research use only, not a diagnosis."}

PNEUMONIA = _card("nickmuchi/vit-finetuned-chest-xray-pneumonia", "Pneumonia ViT", "Frontal chest X-rays only.")
FRACTURE = _card("Hemgg/bone-fracture-detection-using-xray", "Fracture ViT", "Bone X-rays only; does not locate the fracture.")
BREAST = _card("hugging-science/breast-cancer-detector-2", "Breast ultrasound ViT", "Breast ultrasound only, not mammograms.")
RETINA = _card("Kontawat/vit-diabetic-retinopathy-classification", "Retinopathy ViT", "Retinal fundus photos only; modest reported accuracy.")

@lru_cache
def _hf(repo):
    from transformers import pipeline
    return pipeline("image-classification", model=repo)

def _run_roboflow(img, model_id, thr):
    import os, requests
    buf = io.BytesIO()
    img.save(buf, "JPEG")
    r = requests.post(f"https://serverless.roboflow.com/{model_id}", params={"api_key": os.getenv("ROBOFLOW_API_KEY")},
                      data=base64.b64encode(buf.getvalue()), headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=60)
    if not r.ok:
        raise RuntimeError(f"Roboflow returned {r.status_code}. Check the key and model ID.")
    preds = r.json().get("predictions", [])
    if isinstance(preds, dict):
        preds = [{"class": k, **v} for k, v in preds.items()]
    return [{"label": p["class"], "confidence": round(p["confidence"], 3),
             "box": [round(p["x"] - p["width"] / 2), round(p["y"] - p["height"] / 2),
                     round(p["x"] + p["width"] / 2), round(p["y"] + p["height"] / 2)] if "x" in p else None}
            for p in preds if p["confidence"] >= thr]

@lru_cache
def _xray():
    import torchxrayvision as xrv
    return xrv.models.DenseNet(weights="densenet121-res224-all").eval()

@lru_cache
def _leaf():
    from transformers import pipeline
    return pipeline("image-classification", model=PLANT)

def _run_xray(img, thr, specialist):
    import torch, torchxrayvision as xrv
    a = xrv.datasets.normalize(np.array(img.convert("L"), dtype=np.float32), 255)[None]
    a = xrv.datasets.XRayResizer(224)(xrv.datasets.XRayCenterCrop()(a))
    model = _xray()
    with torch.no_grad():
        scores = model(torch.from_numpy(a)[None])[0].tolist()
    lung = {"Atelectasis", "Consolidation", "Infiltration", "Pneumothorax", "Edema", "Emphysema",
            "Fibrosis", "Effusion", "Pneumonia", "Nodule", "Mass", "Lung Lesion", "Lung Opacity"}
    found = [{"label": n, "confidence": round(s, 3), "box": None} for n, s in zip(model.pathologies, scores)
             if n and s >= max(thr, .5) and (not specialist.startswith("Cancer") or n in {"Mass", "Nodule", "Lung Lesion"}) and (specialist != "Pulmonary" or n in lung)]
    return sorted(found, key=lambda f: -f["confidence"])[:5]

def _run_gemini(img, specialist, lang):
    buf = io.BytesIO()
    small = img.copy()
    small.thumbnail((1280, 1280))
    small.save(buf, "PNG")
    prompt = (f"You assist with {specialist} image review. Describe only visible features, in {lang}. "
              "If the image is unsuitable or nothing is clear, return an empty list and say why. Never diagnose. "
              'Return JSON: {"summary": str, "observations": [{"label": str, "evidence": str, '
              '"box_2d": [ymin,xmin,ymax,xmax] scaled 0-1000, or null}]}')
    url = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    text = llm.chat([{"role": "user", "content": [{"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": url}}]}], llm.VISION,
                    response_format={"type": "json_object"})
    data = json.loads(text)
    found = []
    for o in data.get("observations", []):
        b = o.get("box_2d")
        box = [round(b[1]*img.width/1000), round(b[0]*img.height/1000),
               round(b[3]*img.width/1000), round(b[2]*img.height/1000)] if b and len(b) == 4 else None
        found.append({"label": o["label"], "evidence": o.get("evidence", ""), "confidence": None, "box": box})
    return found, data.get("summary", "")

def infer(img, model, thr, specialist, lang):
    if "kind" not in model:
        return vision.infer(img, model, thr)
    start, summary = time.perf_counter(), ""
    if model["kind"] == "xray":
        found = _run_xray(img, thr, specialist)
    elif model["kind"] == "hf":
        found = [{"label": p["label"], "confidence": round(p["score"], 3), "box": None}
                 for p in _hf(model["repo"])(img, top_k=3) if p["score"] >= thr]
    elif model["kind"] == "roboflow":
        found = _run_roboflow(img, model["repo"], thr)
    elif model["kind"] == "plant":
        found = [{"label": p["label"], "confidence": round(p["score"], 3), "box": None}
                 for p in _leaf()(img, top_k=3) if p["score"] >= thr]
    else:
        found, summary = _run_gemini(img, specialist, lang)
    return {"findings": found, "summary": summary, "model": model["name"], "version": model["version"],
            "limitations": model["note"], "seconds": round(time.perf_counter() - start, 2)}
