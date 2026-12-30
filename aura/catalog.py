"""Model and dataset catalogue. Accuracy figures are the publishers' own."""
import json
import streamlit as st
from aura import auto, vision

# model, where to use it, training data, reported accuracy (%)
ROWS = [
 ("TorchXRayVision DenseNet121", "Radiology / Cancer signs", "Several public chest X-ray datasets", None),
 ("Pneumonia ViT", "Pulmonary", "Chest X-ray Pneumonia", 95.51),
 ("Fracture ViT", "Orthopedic", "Not stated by publisher", 97.69),
 ("Skin lesion ViT", "Skin cancer / Dermatology", "See model card", 96.95),
 ("Brain MRI Swin", "Brain tumour (MRI)", "Unnamed image folder", 96.47),
 ("Breast ultrasound ViT", "Breast imaging", "Breast Ultrasound Images (about 1,578)", None),
 ("Retinopathy ViT", "Ophthalmology", "Not stated by publisher", 72.87),
 ("PlantVillage MobileNetV2", "Agro (plant)", "PlantVillage", 95.41),
 ("AI vision review", "All areas", "General-purpose model, not medical", None),
 ("Roboflow connector", "Your choice", "Your Roboflow project", None)]

def page():
    st.markdown('<div class="verdict"><h3>Model and dataset library</h3><p>Nine analysis options and a Roboflow connector. Accuracy is reported by each publisher on its own data, is not comparable between models, and has not been verified by AURA.</p></div>', unsafe_allow_html=True)
    term = st.text_input("Search models or datasets").lower()
    cols = st.columns(2)
    for i, (name, area, data, acc) in enumerate(r for r in ROWS if term in " ".join(map(str, r)).lower()):
        with cols[i % 2].container(border=True):
            st.subheader(name)
            st.caption(f"{area} | Data: {data}")
            if acc: st.progress(acc / 100, text=f"Publisher-reported accuracy {acc}%")
            else: st.caption("No single accuracy figure recorded here.")
    local = json.loads((vision.ROOT / "models.json").read_text())
    if local: st.dataframe(local)
