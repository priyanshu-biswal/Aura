# AURA
Run: `pip install -r requirements.txt` then `streamlit run app.py`

## Add a model
Put trained Ultralytics weights (detection or classification) in `weights/`, then register them in `models.json`:

    [{"specialist": "Agro (plant)", "name": "Leaf classifier", "version": "1.0",
      "weights": "weights/leaf.pt", "dataset": "name and size", "metrics": "your measured results"}]

`specialist` must match a name in the app. Only load weights you trust. COCO-pretrained YOLO weights are not medical or crop models.

## Not built yet
Grad-CAM and segmentation, second opinion, voice, processing timeline, Crop Health Radar, guided demo, research charts.

## Key safety
`.env` holds your API key. Never commit or share it.
