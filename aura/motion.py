"""Scroll-linked story sections, animated logo and button effects (CSS only)."""
import streamlit as st
from aura import ui

CSS = """<style>
.logo{display:inline-flex;align-items:center;gap:.8rem;cursor:pointer}
.orb{position:relative;width:44px;height:44px;transition:transform .5s}
.orb i{position:absolute;inset:0;border-radius:50%;border:2px solid transparent;border-top-color:#74B7A5;border-bottom-color:#74B7A5;animation:turn 5s linear infinite}
.orb i:nth-child(2){inset:7px;border-color:transparent #C8B99B;animation-duration:3s;animation-direction:reverse}
.orb i:nth-child(3){inset:17px;border:0;background:#74B7A5;animation:beat 2s ease-in-out infinite alternate}
.logo b{font:400 2.1rem 'Instrument Serif',serif;letter-spacing:.2em;background:linear-gradient(90deg,#F1F0E9 35%,#74B7A5,#C8B99B,#F1F0E9 65%);background-size:300% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;animation:shine 6s linear infinite;transition:letter-spacing .4s}
.logo:hover .orb{transform:scale(1.25) rotate(180deg)}.logo:hover b{letter-spacing:.34em}
@keyframes turn{to{transform:rotate(360deg)}}@keyframes beat{to{transform:scale(1.6);box-shadow:0 0 18px #74B7A5}}@keyframes shine{to{background-position:-300% 0}}
@property --a{syntax:'<angle>';inherits:false;initial-value:0deg}
.stButton button,.stDownloadButton button{border:1px solid transparent!important;border-radius:40px!important;padding:.55rem 1.4rem;background:linear-gradient(#17201d,#17201d) padding-box,conic-gradient(from var(--a),#2f3a36,#74B7A5,#C8B99B,#2f3a36) border-box!important;animation:orbit 4s linear infinite}
.stButton button[kind=primary],.stButton button[data-testid=stBaseButton-primary]{background:linear-gradient(110deg,#74B7A5,#C8B99B,#74B7A5) 0 0/200% 100%!important}
.stButton button:hover,.stDownloadButton button:hover{background:linear-gradient(#C8B99B,#C8B99B)!important;color:#07100D!important;letter-spacing:.04em;box-shadow:0 0 0 5px #74B7A522,0 10px 30px #74B7A544}
@keyframes orbit{to{--a:360deg}}
.story{display:flex;flex-wrap:wrap;align-items:center;gap:4rem;min-height:70vh}
.story.flip{flex-direction:row-reverse}
.story>div{flex:1 1 300px}
.story h3{font-size:clamp(2.6rem,4.5vw,4.4rem);line-height:1.02;margin:.5rem 0;color:#F1F0E9}
.story .say p{font-size:1.15rem;max-width:30rem}
@supports (animation-timeline:view()){
.story .say>*,.tile>span,.tile>h3,.tile>p,h2{animation:up linear both;animation-timeline:view();animation-range:entry 0% entry 90%}
.story .say>h3{animation-range:entry 15% cover 30%}
.story .say>p{animation-range:entry 30% cover 36%}
.story .pic{animation:zoom linear both;animation-timeline:view();animation-range:entry 20% cover 50%}
.tile>div{animation:zoom linear both;animation-timeline:view();animation-range:entry 30% entry 100%}
}
@keyframes up{from{opacity:0;transform:translateY(80px)}}
@keyframes zoom{from{opacity:0;transform:translateY(140px) scale(.65) rotate(-8deg)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>"""

LOGO = '<div class="logo"><span class="orb"><i></i><i></i><i></i></span><b>AURA</b></div>'

def story():
    rows = [("", "01 / HUMAN HEALTH", "Look closer at every scan.", "Upload an image, see what a model flags, and read it in everyday language.", ui.motif("eye")),
            (" flip", "02 / AGRICULTURE", "A second pair of eyes for every leaf.", "Check crop leaves for signs of disease and learn what to inspect next.", ui.motif("leaf")),
            ("", "03 / CONVERSATION", "Ask in your own words.", "Type your question in English, Hindi or Telugu and get a calm, clear answer.", ui.motif("wave"))]
    for flip, tag, title, text, art in rows:
        st.markdown(f'<div class="story{flip}"><div class="say"><span class="mono">{tag}</span><h3>{title}</h3><p>{text}</p></div><div class="pic">{art}</div></div>', unsafe_allow_html=True)
