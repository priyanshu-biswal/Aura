"""Immersive decoration, plain-language results and conversation tools."""
import base64, html, json, os
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from PIL import ImageEnhance, ImageFilter, ImageOps
from aura import llm

def decor():
    lines = "".join(
        f'<path d="M{20+i*14} -50C{190-i*9} 200,{-40+i*17} 450,{90+i*8} 650S{170-i*12} 950,{40+i*13} 1050" stroke="{"#74B7A5" if i%2 else "#C8B99B"}" style="animation-delay:-{i}s"/>'
        for i in range(9))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 1000" preserveAspectRatio="none" fill="none"><style>path{{stroke-dasharray:180 40;animation:f 9s linear infinite}}@keyframes f{{to{{stroke-dashoffset:-440}}}}@media(prefers-reduced-motion:reduce){{path{{animation:none}}}}</style>{lines}</svg>'
    u = base64.b64encode(svg.encode()).decode()
    st.markdown(f"""<style>
.edge{{position:fixed;top:0;bottom:0;width:13vw;pointer-events:none;z-index:0;opacity:.55;background:url(data:image/svg+xml;base64,{u}) center/100% 100%,radial-gradient(ellipse at left,#74B7A540,transparent 70%);animation:breathe 7s ease-in-out infinite alternate}}
.edge.l{{left:0}}.edge.r{{right:0;transform:scaleX(-1)}}
@keyframes breathe{{to{{opacity:.9}}}}
.verdict{{border-left:3px solid #74B7A5;background:linear-gradient(110deg,#1B2622,#141817,#1d1c17,#141817);background-size:300% 100%;animation:sheen 8s linear infinite alternate;padding:1.2rem;margin:.6rem 0}}
.verdict h3{{margin:0;color:#F1F0E9}}.verdict p{{color:#d5d8d2;margin:.4rem 0}}
@keyframes sheen{{to{{background-position:100% 0}}}}
.step{{display:inline-block;border-bottom:2px solid #333d39;padding:.4rem .7rem;margin:.2rem;color:#929A94;font-size:.8rem}}
.step.done{{color:#F1F0E9;border-color:#74B7A5;animation:breathe 2s alternate infinite}}
[data-testid=stChatMessage]{{background:#141817;border-left:2px solid #74B7A5;animation:rise .5s both}}
[data-testid=stFileUploaderDropzone]{{background:#141817;border:1px dashed #74B7A5}}
[data-testid=stWidgetLabel] p,[data-testid=stCheckbox] p,[data-testid=stChatMessage] p{{color:#F1F0E9}}
@media(max-width:900px){{.edge{{display:none}}}}
</style><div class="edge l"></div><div class="edge r"></div>""", unsafe_allow_html=True)

def speak(text, lang):
    code = __import__("aura.assist").assist.CODES.get(lang, "en-IN")
    t = json.dumps(text.replace("*", "").replace("#", "")).replace("</", "<\\/")
    page = f'<button onclick=\'let u=new SpeechSynthesisUtterance(T);u.lang="{code}";speechSynthesis.cancel();speechSynthesis.speak(u)\'>Read aloud</button> <button onclick="speechSynthesis.cancel()">Stop</button><script>const T={t}</script>'
    if hasattr(st, "iframe"): st.iframe(page, height=45)
    else: st.components.v1.html(page, height=45)

def enhance(img):
    with st.expander("View tools (display only; the model reads the original)"):
        b = st.slider("Brightness", .5, 1.8, 1.0)
        c = st.slider("Contrast", .5, 2.2, 1.0)
        mode = st.radio("Filter", ["None", "Sharpen", "Invert", "Grayscale", "Edges"], horizontal=True)
    out = ImageEnhance.Contrast(ImageEnhance.Brightness(img).enhance(b)).enhance(c)
    if mode == "Sharpen": out = out.filter(ImageFilter.UnsharpMask())
    if mode == "Invert": out = ImageOps.invert(out)
    if mode == "Grayscale": out = out.convert("L").convert("RGB")
    if mode == "Edges": out = out.filter(ImageFilter.FIND_EDGES)
    return out

def journey(img, res):
    stages = [("Image received", True), ("Validated", True), ("Model chosen", True),
              ("Analysed", bool(res)), ("Explained", bool(res and res.get("explanation")))]
    st.markdown("".join(f'<span class="step {"done" if d else ""}">{n}</span>' for n, d in stages), unsafe_allow_html=True)
    g = img.convert("L"); a = np.asarray(g)
    vals = [min(np.asarray(g.filter(ImageFilter.FIND_EDGES)).var()/600, 1), 1-abs(a.mean()-127)/127,
            min(a.std()/70, 1), min(min(img.size)/1024, 1)]
    names = ["Sharpness", "Exposure", "Contrast", "Resolution"]
    fig = go.Figure(go.Scatterpolar(r=[v*100 for v in vals+vals[:1]], theta=names+names[:1], fill="toself", line_color="#74B7A5"))
    fig.update_layout(title="Photo quality radar (simple estimates)", height=300, paper_bgcolor="rgba(0,0,0,0)",
                      font_color="#F1F0E9", polar=dict(bgcolor="#141817", radialaxis=dict(range=[0, 100])))
    st.plotly_chart(fig)

def plain(res, lang):
    found = res["findings"]
    if not found:
        title, body = "Nothing clear was picked up", "This does not mean everything is fine. Try a sharper photo, or see an expert if you are worried."
    elif (key := found[0]["label"].lower().replace("_", "").replace(" ", "").replace("-", "")) == "normal" or any(w in key for w in ("notumor", "nevi", "benign", "dermatofibroma", "notfract", "nofract", "nodr")):
        title, body = "Closest to a lower-concern pattern: " + found[0]["label"].replace("_", " "), "This does not rule out disease, injury or cancer. See a doctor if you have symptoms or notice changes."
    elif "healthy" in found[0]["label"].lower():
        title, body = "The leaf looks healthy to the model", "Keep checking your plants for new spots, yellowing or insects."
    else:
        s = found[0]["confidence"]
        strength = "a visual observation" if s is None else "a strong signal" if s >= .8 else "a moderate signal" if s >= .6 else "a weak signal"
        title = "Worth checking: " + found[0]["label"].replace("___", ", ").replace("_", " ")
        body = f"This is {strength} from a computer model, not a confirmed result. " + (
            "Show the affected plant to a local agriculture officer before treating it." if "Agro" in res["specialist"]
            else "Show this image and report to a doctor.")
    st.markdown(f'<div class="verdict"><h3>{html.escape(title)}</h3><p>{body}</p></div>', unsafe_allow_html=True)
    if st.toggle("Explain in detail with AI (sends findings text)", True) and "explanation" not in res:
        with st.spinner("Writing a simple explanation"):
            q = "Explain for someone with no technical background, using short headings: What was noticed; What it could mean; What is uncertain; What to do now; When to get urgent help. Define any hard word."
            res["explanation"] = llm.ask([{"role": "user", "content": q}], lang, {k: v for k, v in res.items() if k != "stamp"})
    if res.get("explanation"):
        st.write(res["explanation"])
        speak(res["explanation"], lang)
        if st.button("Regenerate explanation"):
            del res["explanation"]; st.rerun()

def transcribe(audio):
    if not llm.GROQ:
        raise ValueError("Voice input needs a Groq key")
    r = llm.client().audio.transcriptions.create(model="whisper-large-v3-turbo", file=("q.wav", audio))
    return r.text.strip()

def converse(lang):
    S = st.session_state
    st.markdown('<div class="verdict"><h3>Ask AURA</h3><p>General information, not a diagnosis. In an emergency call 112. Text and recordings are sent to your AI provider.</p></div>', unsafe_allow_html=True)
    side, main = st.columns([1, 2.2])
    q = None
    with side:
        topic = st.radio("Topic", ["Health", "Farming"], horizontal=True)
        style = st.select_slider("Answer style", ["Very simple", "Balanced", "Detailed"], "Balanced")
        use_scan = st.toggle("Include my latest scan", bool(S.result), disabled=not S.result)
        with st.expander("Guided description", expanded=True):
            where = st.text_input("Body part" if topic == "Health" else "Crop and plant part")
            days = st.number_input("Days noticed", 0, 365, 1)
            level = st.slider("How bad is it?", 1, 10, 3)
            notes = st.text_area("What do you notice?")
            if st.button("Send description", disabled=not notes):
                q = f"{topic}. Area: {where or 'not given'}. Days: {days}. Severity: {level}/10. {notes}"
        audio = st.audio_input("Speak your question")
        if audio and st.button("Send recording"):
            try:
                q = transcribe(audio.getvalue())
            except Exception as e:
                st.error(f"Could not transcribe ({type(e).__name__}). Voice input works with a Groq key only.")
    with main:
        ideas = (["I have had a fever since yesterday", "How can I protect my eyes?", "Questions to ask my doctor"] if topic == "Health"
                 else ["Why are leaves turning yellow?", "How do I prevent fungal disease?", "How do I inspect for pests?"])
        for col, idea in zip(st.columns(3), ideas):
            if col.button(idea): q = idea
        typed = st.chat_input("Type your question")
        q = typed or q
        if q:
            S.chat.append({"role": "user", "content": q})
            if any(w in q.lower() for w in ["chest pain", "can't breathe", "unconscious", "severe bleeding", "poison", "suicid", "सीने में दर्द", "ఛాతీ నొప్పి"]):
                S.chat.append({"role": "assistant", "content": "**This may be urgent. Call 112 or go to the nearest hospital now. Do not wait for an online answer.**"})
            else:
                history = S.chat[:-1] + [{"role": "user", "content": f"{q}\n(Topic: {topic}. Answer style: {style}. End with one useful follow-up question.)"}]
                context = {k: v for k, v in S.result.items() if k != "stamp"} if use_scan and S.result else None
                with st.spinner("AURA is thinking"):
                    S.chat.append({"role": "assistant", "content": llm.ask(history, lang, context)})
        if not S.chat: st.info("Pick a suggestion, type, speak, or fill in the guided description.")
        for m in S.chat: st.chat_message(m["role"]).write(m["content"])
        if S.chat:
            speak(S.chat[-1]["content"], lang)
            a, b = st.columns(2)
            a.download_button("Save conversation", "\n\n".join(f'{m["role"]}: {m["content"]}' for m in S.chat), "aura-chat.txt")
            b.button("Clear conversation", on_click=S.chat.clear)
