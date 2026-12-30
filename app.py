import json, uuid
from datetime import datetime
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from aura import catalog, care, assist, intro, auto, extras, llm, motion, ui, vision

load_dotenv()
st.set_page_config(page_title="AURA", layout="wide")
st.markdown(ui.CSS, unsafe_allow_html=True)
extras.decor()
intro.mount()
st.markdown(motion.CSS, unsafe_allow_html=True)
S = st.session_state
for k, v in {"page": "Command", "history": [], "chat": [], "result": None}.items():
    S.setdefault(k, v)

def go(page, specialist=None):
    S.page = page
    if specialist: S.specialist = specialist

def md(x): st.markdown(x, unsafe_allow_html=True)

cols = st.columns([2.2, 1.2, 1.1, 1.2, 1, 1.1, 1.2, 1, 1.5])
cols[0].markdown(motion.LOGO, unsafe_allow_html=True)
for c, p in zip(cols[1:8], ["Command", "Scan lab", "Converse", "Voice", "Camera", "Research", "Care"]):
    c.button(p, on_click=go, args=(p,), type="primary" if S.page == p else "secondary")
lang = cols[8].selectbox("Language", list(assist.CODES), label_visibility="collapsed")
md('<div class="rule"></div>')
assist.mount(lang)

if S.page == "Command":
    left, right = st.columns([1.15, 1])
    with left:
        md('<div class="hero"><h1>Intelligence that sees beyond the visible.</h1>'
           '<p>An integrated intelligence system for human health and agricultural discovery.</p></div>')
        st.button("Begin an investigation", type="primary", on_click=go, args=("Scan lab",))
    with right: md(ui.hero_art())
    motion.story()
    md("<h2>Choose your field of investigation.</h2>")
    tiles = [("01", "Human health", "eye", "Investigate medical images.", "Scan lab", "Ophthalmology"),
             ("02", "AURA Agro", "leaf", "Examine crop diseases and pests.", "Scan lab", "Agro (plant)"),
             ("03", "Symptom intelligence", "wave", "Explore symptoms in conversation.", "Converse", None),
             ("04", "Research laboratory", "data", "Inspect models and metrics.", "Research", None)]
    row1, row2 = st.columns([1.6, 1]), st.columns([1, 1.6])
    for col, (n, title, art, text, page, spec) in zip([*row1, *row2], tiles):
        with col:
            md(f'<div class="tile"><div style="max-width:280px">{ui.motif(art)}</div><span class="mono">{n}</span><h3>{title}</h3><p>{text}</p></div>')
            st.button(f"Open {title}", on_click=go, args=(page, spec))
    md("<h2>Investigation history</h2>")
    if not S.history: md("<p>No investigations yet. Your first analysis will appear here.</p>")
    for h in reversed(S.history):
        md(f'<div class="rule"></div><span class="mono">{h["time"]} / {h["specialist"]} / {h["model"]} / completed</span><p>{h["summary"]}</p>')

elif S.page == "Scan lab":
    left, mid, right = st.columns([1, 2.6, 1.2])
    with left:
        spec = st.selectbox("Specialist (your choice sets routing)", list(vision.SPECIALISTS), key="specialist")
        up = st.file_uploader("Image", type=["jpg", "jpeg", "png", "dcm"])
        st.text_input("Roboflow model ID (optional)", key="rf_id", placeholder="project-name/1")
    if not up:
        S.result = None
        mid.info("Drop an image to begin. It is held in memory for this session and not saved to disk.")
        st.stop()
    try:
        img, meta = vision.load(up.name, up.getvalue())
    except Exception as e:
        mid.error(f"Could not read this image. {e}")
        st.stop()
    stamp = (up.file_id, spec)
    if S.result and S.result["stamp"] != stamp: S.result = None
    issues, warning = vision.quality(img), vision.compatibility(img, meta, spec)
    models = auto.models_for(spec)
    with left:
        md(f'<p class="mono">{img.width} × {img.height} px<br>Quality: {", ".join(issues) or "no basic issues"}</p>')
        if warning: st.warning(warning)
        model = st.selectbox("Model", models, format_func=lambda m: m["name"]) if models else None
        if model and "note" in model: st.caption(model["note"])
        thr = st.slider("Confidence threshold", .1, .9, .4)
        ok = st.checkbox("I confirm this is the right image type") if warning else True
        if model.get("kind") == "roboflow":
            ok = st.checkbox("Send this image to Roboflow") and ok
        if model.get("kind") == "gemini":
            ok = st.checkbox(f"Send this image to {llm.NAME} for review") and ok
        if st.button("Analyse image", type="primary", disabled=not (model and ok)):
            try:
                with st.spinner("Running model inference"):
                    res = auto.infer(img, model, thr, spec, lang)
                res.update(stamp=stamp, id=uuid.uuid4().hex[:8], specialist=spec, quality=issues, warning=warning)
                S.result = res
                S.history.append({"time": datetime.now().strftime("%d %b %H:%M"), "specialist": spec, "model": res["model"],
                                  "summary": ", ".join(f["label"] for f in res["findings"]) or "No finding above threshold"})
            except Exception as e:
                st.error(f"Inference failed: {e}")
    res = S.result
    with mid:
        show = st.toggle("Annotations", True)
        fig = px.imshow(extras.enhance(img))
        for i, f in enumerate(res["findings"] if res and show else []):
            if f["box"]:
                x0, y0, x1, y1 = f["box"]
                fig.add_shape(type="rect", x0=x0, y0=y0, x1=x1, y1=y1, line_color="#74B7A5")
                fig.add_annotation(x=x0, y=y0, text=str(i + 1), font_color="#F1F0E9")
        fig.update_layout(height=680, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="#0B0D0D", dragmode="pan")
        fig.update_xaxes(visible=False); fig.update_yaxes(visible=False)
        st.plotly_chart(fig, config={"scrollZoom": True})
        extras.journey(img, res)
    with right:
        st.subheader("Findings")
        if not res: st.caption("Nothing analysed yet.")
        else:
            extras.plain(res, lang)
            if res.get("summary"): st.write(res["summary"])
            st.caption(res.get("limitations", ""))
            for i, f in enumerate(res["findings"], 1):
                with st.expander(f'{i}. {f["label"]}'):
                    if f["confidence"] is None: st.write(f.get("evidence", ""))
                    else: st.progress(f["confidence"], text=f'Model score {f["confidence"]:.0%}')
                    st.write(f'Box: {f["box"]}' if f["box"] else "No location available.")
                    st.caption("A box shows where the model responded, not why. Confidence is not disease probability.")
            st.caption(f'{res["model"]} v{res["version"]}, {res["seconds"]} s')
            public = {k: v for k, v in res.items() if k != "stamp"}
            report = "# AURA investigation report\n\nResearch aid only, not a diagnosis. See a qualified professional.\n\n```json\n" + json.dumps(public, indent=2, ensure_ascii=False) + "\n```\n"
            st.download_button("Download report", report, f'aura-{res["id"]}.md')

elif S.page == "Converse":
    extras.converse(lang)

elif S.page == "Voice":
    assist.voice(lang)

elif S.page == "Care":
    care.page()

elif S.page == "Camera":
    assist.camera(lang)

else:
    catalog.page()
