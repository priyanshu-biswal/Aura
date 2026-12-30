# AURA

**AURA** is an interactive, multilingual research and decision-support interface for health and agriculture. It combines image analysis, general-purpose AI review, symptom or crop conversations, voice tools, camera screening, care planning, model research, and downloadable reports.

Built with **Streamlit**, AURA provides a desktop-style workspace for exploring human health and plant-health information. It is a research aid, not a medical or agricultural diagnosis tool.

> [!WARNING]
> AURA does not diagnose disease or confirm injury. AI observations and model scores can be incorrect or out of context. Consult a qualified healthcare professional or agriculture expert for real-world decisions. In an emergency, call your local emergency number.

## Features

### Investigation workspace
- Upload JPG, PNG, or single-frame grayscale DICOM images.
- Choose a specialist area and confidence threshold.
- Inspect model findings, optional bounding boxes, image-quality estimates, annotations, and report metadata.
- Download an investigation report as Markdown.
- Keep investigation history in the current Streamlit session.

### Supported specialists
- Ophthalmology
- Radiology and chest cancer signals
- Pulmonary screening
- Orthopedic imaging
- Dermatology and skin cancer
- Breast imaging
- Brain tumour MRI
- Plant and crop disease

### AI and model options
- Hugging Face image classifiers for several medical and dermatology use cases.
- TorchXRayVision DenseNet121 for frontal chest X-rays.
- MobileNetV2 PlantVillage for leaf-disease classification.
- Optional Roboflow serverless model inference.
- Optional Groq or xAI general-purpose text and vision review.
- User-provided Ultralytics detection or classification weights.

### Supporting tools
- Symptom and farming conversation topics.
- Groq-powered audio transcription.
- Browser-based voice playback and microphone assistance.
- Camera-based visual screening.
- A care visit-note planner and warning-sign checklist.
- A searchable model and dataset catalogue.
- Interface assistance in more than 20 languages.

## Quick start

### 1. Create a virtual environment

**Windows (PowerShell):**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure an AI provider

Create a `.env` file in the project root:

```dotenv
# Required for general text/vision review and optional voice transcription
LLM_API_KEY=your_api_key

# Optional model overrides
LLM_MODEL=your_text_model
LLM_VISION_MODEL=your_vision_model

# Optional Roboflow connector
ROBOFLOW_API_KEY=your_roboflow_api_key
```

A key beginning with `gsk_` is treated as a Groq key. Other keys use the xAI-compatible OpenAI endpoint. Groq voice transcription additionally requires an applicable Groq key.

You can run AURA without `LLM_API_KEY` to use the built-in or registered local models that do not require hosted AI. Hosted AI features will be unavailable until a key is configured.

### 4. Run the app

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, typically `http://localhost:8501`.

## Configuration

### Custom Ultralytics models

AURA can load a local Ultralytics YOLO classification or detection model.

1. Place trusted model weights in `weights/`.
2. Add an entry to `models.json`.
3. Make sure `specialist` exactly matches the specialist name in the app.

```json
[
  {
    "specialist": "Agro (plant)",
    "name": "Leaf classifier",
    "version": "1.0",
    "weights": "weights/leaf.pt",
    "dataset": "Plant dataset name and sample count",
    "metrics": "Measured validation accuracy or other appropriate metrics"
  }
]
```

`models.json` is currently empty, so the application starts without custom local weights. The built-in Hugging Face, TorchXRayVision, and general AI options remain available where supported.

Only use weights you trust and have permission to use. Classifier and detector names determine how findings are displayed; they do not add medical validation. Never use COCO-pretrained or generic weights as a substitute for a domain-specific medical or crop model.

### Roboflow models

Enter a Roboflow model ID such as `project-name/1` in the Scan lab. Set `ROBOFLOW_API_KEY` in `.env`, then use the optional Roboflow model option. Images are sent to Roboflow only after you explicitly enable the model and confirm the upload.

## Project structure

```text
aura/
├── app.py                  # Streamlit application entry point
├── models.json             # Registry for custom Ultralytics weights
├── requirements.txt        # Python dependencies
├── media/                  # Intro and narration assets
├── weights/                # Place custom .pt model weights here
└── aura/
    ├── auto.py             # Model routing and inference
    ├── assist.py           # Languages, voice, camera, and helper UI
    ├── care.py             # Care planning and visit notes
    ├── catalog.py          # Model and dataset catalogue
    ├── extras.py           # Conversations, report helpers, and UI extras
    ├── intro.py            # Opening experience
    ├── llm.py              # Groq/xAI text and vision integration
    ├── motion.py           # Presentation and motion styles
    ├── ui.py               # Shared visual components
    └── vision.py           # Image loading and local model registry
```

## Privacy and data handling

- Uploaded images are held in Streamlit session memory; the app does not write them to disk.
- Investigation history and reports remain in the current session.
- Opening a hosted AI review sends the relevant image or findings text to the configured provider.
- Voice recordings are sent to the configured provider for transcription or conversation.
- Symptom text and optional latest findings may be sent to the AI provider.
- A `.env` file is expected to contain API secrets. Never commit or share it, or publish a live deployment with credentials exposed.
- Confirm your provider's retention, privacy, and data-processing terms before using sensitive data.

## Important limitations

- Model confidence is not disease probability.
- Bounding boxes indicate model response locations, not a clinical explanation.
- Publisher-reported accuracy is not cross-model performance or clinical validation.
- Results may be unreliable with poor lighting, low resolution, blur, wrong image type, or out-of-distribution data.
- DICOM support is limited to single-frame grayscale images.
- Browser voice features depend on supported browsers and operating-system speech services.
- General-purpose AI review is approximate and is not a validated diagnostic model.

## Troubleshooting

### AI features show “AI is unavailable”
Add a valid `LLM_API_KEY` to `.env`, then restart Streamlit.

### A model download or hosted request fails
Check internet access, provider credits or quotas, API-key validity, and model-name environment variables.

### Voice transcription is unavailable
Voice transcription currently requires a Groq key. Camera and text features may still work when the key is for Groq or xAI.

### A custom model is not listed
Check that:
- the weight file exists at the path in `models.json`;
- the JSON is valid;
- `specialist` exactly matches an app specialist;
- the weight file is compatible with the Ultralytics task.

### Streamlit cannot find dependencies
Activate the virtual environment and run `pip install -r requirements.txt` again.
