"""Languages, floating helper, hover tips, voice and camera pages."""
import hashlib, json
import streamlit as st
from PIL import Image
from aura import auto, extras, llm

CODES = {"English":"en-IN","Hindi":"hi-IN","Telugu":"te-IN","Tamil":"ta-IN","Kannada":"kn-IN","Malayalam":"ml-IN","Marathi":"mr-IN","Bengali":"bn-IN","Urdu":"ur-IN","Spanish":"es-ES","French":"fr-FR","German":"de-DE","Portuguese":"pt-BR","Italian":"it-IT","Russian":"ru-RU","Arabic":"ar-SA","Chinese":"zh-CN","Japanese":"ja-JP","Korean":"ko-KR","Indonesian":"id-ID","Turkish":"tr-TR","Vietnamese":"vi-VN","Swahili":"sw-KE"}

TIPS = {"Command":"Your dashboard: all areas and your history.","Scan lab":"Upload an image for AI analysis.","Converse":"Type or record health and farming questions.","Voice":"Talk with AURA and hear it reply.","Camera":"Take a photo for a visual screening.","Research":"See which models are used.","Language":"Choose your language.","Begin an investigation":"Start by uploading an image.","Specialist":"Pick the type of image you have.","Analyse image":"Run the model on your image.","Confidence threshold":"Higher shows only stronger signals.","Annotations":"Show or hide boxes.","Upload":"Choose a JPG, PNG or DICOM file.","Read aloud":"Hear this text.","AURA":"Click to return to the dashboard."}
UI = list(TIPS) + list(TIPS.values()) + ["Intelligence that sees beyond the visible.","An integrated intelligence system for human health and agricultural discovery.","Choose your field of investigation.","Investigation history","Human health","AURA Agro","Symptom intelligence","Research laboratory","Look closer at every scan.","A second pair of eyes for every leaf.","Ask in your own words.","Findings","Ask AURA","AURA helper","Talk to me","Read this page","Mute","Ask how to use the app","Hover over anything and I will explain it."]

@st.cache_data(show_spinner="Translating the interface")
def _translate(lang):
    out = llm.chat([{"role":"user","content":f"Translate each string into {lang} for an app interface. Keep the name AURA. Return a JSON object mapping each English string to its translation: {json.dumps(UI)}"}], response_format={"type":"json_object"})
    return json.loads(out)

def _frame(script):
    html = f"<script>{script}</script>"
    if hasattr(st, "iframe"): st.iframe(html, height=1)
    else: st.components.v1.html(html, height=1)

JS = r"""
(()=>{const D=()=>window.__aura,doc=document,T=s=>D().dict[s]||s;
const el=(tag,css,p)=>{const e=doc.createElement(tag);e.style.cssText=css;(p||doc.body).appendChild(e);return e};
let muted=false;
window.__auraSay=t=>{if(muted)return;speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t.replace(/[*#|_]/g,''));u.lang=D().code;const v=speechSynthesis.getVoices().find(v=>v.lang.startsWith(u.lang.slice(0,2)));if(v)u.voice=v;speechSynthesis.speak(u)};
const root=el('div','position:fixed;right:22px;bottom:22px;z-index:999999;font:14px Manrope,sans-serif;color:#F1F0E9;text-align:right');root.id='aura-bot';
const panel=el('div','display:none;width:290px;text-align:left;background:#141817;border:1px solid #74B7A5;border-radius:16px;padding:14px;margin-bottom:10px;box-shadow:0 12px 40px #000a',root);
const orb=el('button','width:64px;height:64px;border-radius:50%;border:0;cursor:pointer;font-weight:700;color:#07100D;background:conic-gradient(#74B7A5,#C8B99B,#74B7A5)',root);orb.textContent='AI';orb.setAttribute('aria-label','AURA helper');
orb.animate([{boxShadow:'0 0 0 0 #74B7A588'},{boxShadow:'0 0 0 18px #74B7A500'}],{duration:2000,iterations:Infinity});
const title=el('b','display:block',panel),msg=el('div','margin:8px 0;color:#d5d8d2;max-height:160px;overflow:auto',panel),input=el('input','width:100%;padding:8px;background:#0B0D0D;color:#F1F0E9;border:1px solid #333d39;border-radius:8px',panel);
const btn=(name,fn)=>{const b=el('button','margin:8px 4px 0 0;padding:6px 10px;border-radius:20px;border:1px solid #74B7A5;background:#1B211F;color:#F1F0E9;cursor:pointer',panel);b.dataset.n=name;b.onclick=fn};
const reply=t=>{panel.style.display='block';msg.textContent=t;window.__auraSay(t)};
const en=e=>{const w=doc.createTreeWalker(e,4);let n,s='';while(n=w.nextNode())s+=n._en||n.nodeValue;return s.trim()};
const go=name=>{const b=[...doc.querySelectorAll('.stButton button')].find(b=>en(b)===name);if(b)b.click();return !!b};
const answer=q=>{q=q.toLowerCase();const words={'Command':['home','dashboard'],'Scan lab':['scan','upload'],'Camera':['camera','photo'],'Voice':['voice','speak','talk'],'Converse':['chat','symptom','question'],'Research':['research','model']};
for(const k in words)if(words[k].some(w=>q.includes(w))){go(k);return reply(T(D().tips[k]))}
if(q.includes('emergency'))return reply('Call 112 now.');
if(q.includes('read'))return readPage();
reply('Try: home, scan, camera, voice, chat or research. For health questions, open Voice. In an emergency call 112.')};
const readPage=()=>{const m=doc.querySelector('[data-testid=stMainBlockContainer]')||doc.querySelector('.block-container');window.__auraSay([...m.querySelectorAll('h1,h2,h3,p')].filter(e=>!e.closest('button')).map(e=>e.innerText).join('. ').slice(0,1500))};
input.onkeydown=e=>{if(e.key==='Enter'&&input.value){answer(input.value);input.value=''}};
btn('Talk to me',()=>{const R=window.SpeechRecognition||window.webkitSpeechRecognition;if(!R)return reply('Voice commands need Chrome or Edge.');speechSynthesis.cancel();const r=new R();r.lang='en-IN';r.onresult=e=>answer(e.results[0][0].transcript);r.onerror=()=>reply('I could not hear you. Please allow the microphone.');msg.textContent='Listening...';r.start()});
btn('Read this page',readPage);
btn('Mute',()=>{muted=!muted;speechSynthesis.cancel();msg.textContent=muted?'Muted':'Sound on'});
orb.onclick=()=>{const open=panel.style.display==='none';panel.style.display=open?'block':'none';if(open)reply(T('Hover over anything and I will explain it.'))};
const tip=el('div','position:fixed;display:none;z-index:999999;max-width:240px;padding:8px 12px;background:#F1F0E9;color:#0B0D0D;border-radius:8px;font:13px Manrope,sans-serif;pointer-events:none');
doc.addEventListener('mousemove',e=>{const h=e.target.closest('button,[data-testid=stSelectbox],[data-testid=stFileUploader],[data-testid=stSlider],[data-testid=stCheckbox],[data-testid=stAudioInput],[data-testid=stCameraInput],[data-testid=stChatInput],input,textarea,.tile,.logo');
if(!h||h.closest('#aura-bot'))return tip.style.display='none';
const s=h.matches('.logo')?'AURA':en(h),k=Object.keys(D().tips).find(k=>s.startsWith(k));
const text=k?T(D().tips[k]):h.matches('input,textarea')?'Type here.':s?'Select: '+s.slice(0,60):'Use this control.';
tip.textContent=text;tip.style.display='block';tip.style.left=Math.min(e.clientX+14,innerWidth-260)+'px';tip.style.top=Math.min(e.clientY+18,innerHeight-70)+'px';if(panel.style.display!=='none'&&msg.textContent!==text)msg.textContent=text});
doc.addEventListener('click',e=>{if(e.target.closest('.logo'))go('Command')});
const apply=()=>{const w=doc.createTreeWalker(doc.body,4);let n;while(n=w.nextNode()){if(n.parentElement.closest('script,style,textarea,#aura-bot'))continue;if(n.nodeValue!==n._out)n._en=n.nodeValue;const k=n._en.trim(),out=D().dict[k]?n._en.replace(k,D().dict[k]):n._en;n._out=out;if(n.nodeValue!==out)n.nodeValue=out}};
window.__auraApply=()=>{apply();title.textContent=T('AURA helper');input.placeholder=T('Ask how to use the app');panel.querySelectorAll('[data-n]').forEach(b=>b.textContent=T(b.dataset.n))};
let wait;new MutationObserver(()=>{clearTimeout(wait);wait=setTimeout(apply,120)}).observe(doc.body,{childList:true,subtree:true,characterData:true});
window.__auraApply()})();
"""

def mount(lang):
    words = {}
    if lang != "English":
        try: words = _translate(lang)
        except Exception as e: st.caption(f"Interface translation unavailable ({type(e).__name__}).")
    data = json.dumps({"dict": words, "tips": TIPS, "code": CODES[lang]}).replace("</", "<\\/")
    js = json.dumps(JS).replace("</", "<\\/")
    _frame(f"const p=window.parent;p.__aura={data};if(p.__auraApply)p.__auraApply();else{{const s=p.document.createElement('script');s.textContent={js};p.document.body.appendChild(s)}}")

def say(text):
    t = json.dumps(text).replace("</", "<\\/")
    _frame(f"setTimeout(()=>window.parent.__auraSay&&window.parent.__auraSay({t}),600)")

def voice(lang):
    S = st.session_state
    st.markdown('<div class="verdict"><h3>Talk with AURA</h3><p>Record, stop, and AURA answers aloud. You can also say "open camera". Recordings go to your AI provider. Emergency: call 112.</p></div>', unsafe_allow_html=True)
    if st.button("Start: let AURA greet me"):
        S.spoken = llm.ask([{"role":"user","content":"Greet me in one sentence and ask how you can help."}], lang)
        say(S.spoken)
    audio = st.audio_input("Speak to AURA")
    if audio and (h := hashlib.md5(audio.getvalue()).hexdigest()) != S.get("heard"):
        S.heard = h
        try: text = extras.transcribe(audio.getvalue())
        except Exception as e:
            st.error(f"Could not transcribe ({type(e).__name__})."); return
        S.chat.append({"role":"user","content":text})
        ask = text + "\n(Spoken chat: answer in under 80 words and end with a question. If I only ask to open a page, reply exactly GO:Command, GO:Scan lab, GO:Camera, GO:Converse or GO:Research.)"
        reply = llm.ask(S.chat[-9:-1] + [{"role":"user","content":ask}], lang)
        if reply.startswith("GO:") and reply[3:].strip() in ("Command","Scan lab","Camera","Converse","Research"):
            S.page = reply[3:].strip(); st.rerun()
        S.chat.append({"role":"assistant","content":reply})
        say(reply)
    for m in S.chat[-6:]: st.chat_message(m["role"]).write(m["content"])

def camera(lang):
    st.markdown('<div class="verdict"><h3>Camera screening</h3><p>Describes visible signs only. It cannot diagnose illness, and a normal result does not rule one out.</p></div>', unsafe_allow_html=True)
    left, right = st.columns([1.4, 1])
    with left:
        focus = st.radio("Focus", ["Skin", "Eye", "Plant leaf"], horizontal=True)
        on = st.toggle("Enable camera")
        shot = st.camera_input("Take a clear, well-lit photo") if on else None
        ok = st.checkbox(f"I agree to send this photo to {llm.NAME}")
    with right:
        if shot and st.button("Screen this photo", disabled=not ok):
            try:
                img = Image.open(shot).convert("RGB"); img.thumbnail((1024, 1024))
                with st.spinner("Looking"):
                    found, summary = auto._run_gemini(img, focus, lang)
                st.write(summary)
                for f in found: st.markdown(f"**{f['label']}**: {f['evidence']}")
                st.info("Ask a doctor or agriculture officer to confirm, especially if it is painful, spreading or getting worse.")
                say(summary)
            except Exception as e:
                st.error(f"Screening failed ({type(e).__name__}). Check your key and model.")
