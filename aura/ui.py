import base64, math
import streamlit as st

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Manrope:wght@400;600&family=IBM+Plex+Mono&display=swap');
.stApp{background:#0B0D0D;color:#F1F0E9;font-family:Manrope,sans-serif}
header[data-testid=stHeader]{display:none}
.block-container{max-width:1400px;padding-top:1.2rem}
h1,h2,h3{font-family:'Instrument Serif',serif!important;font-weight:400!important}
.hero h1{font-size:clamp(3rem,6vw,5.8rem);line-height:.98;margin:3rem 0 1.5rem}
p,.muted{color:#929A94}
.mark{font:2rem 'Instrument Serif',serif;letter-spacing:.18em}
.mono{font:.75rem 'IBM Plex Mono',monospace;color:#929A94}
.rule{border-top:1px solid #2a322f;margin:1rem 0}
.stButton button{border-radius:2px;border:1px solid #2f3a36;background:transparent;color:#F1F0E9;transition:.25s}
.stButton button:hover{border-color:#74B7A5;color:#74B7A5}
.stButton button[kind=primary]{background:#74B7A5;color:#0B0D0D;border:0}
.tile{border-top:1px solid #C8B99B55;background:#141817;padding:1.2rem;min-height:230px;display:flex;flex-direction:column;justify-content:flex-end}
.tile h3{font-size:2.1rem;margin:0}
img.art{width:100%}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}

.stButton button p,.stDownloadButton button p{color:inherit!important;font-weight:600;font-size:.95rem}
.stButton button,.stDownloadButton button{color:#F1F0E9;background:#1B211F;border:1px solid #52655e;border-radius:2px;position:relative;overflow:hidden;transition:transform .25s,box-shadow .25s,background .25s}
.stButton button[kind=primary],.stButton button[data-testid=stBaseButton-primary]{background:#74B7A5;color:#07100D;border-color:#74B7A5}
.stButton button:hover,.stDownloadButton button:hover{transform:translateY(-3px);box-shadow:0 8px 24px #74B7A540;background:#C8B99B;color:#07100D;border-color:#C8B99B}
.stButton button:active{transform:scale(.96)}
.stButton button:focus-visible{outline:2px solid #F1F0E9;outline-offset:3px}
.stButton button:disabled{opacity:.6;transform:none;box-shadow:none}
.stButton button::after{content:"";position:absolute;top:0;bottom:0;width:40%;left:-60%;background:linear-gradient(90deg,transparent,#ffffff55,transparent);transform:skewX(-20deg)}
.stButton button:hover::after{left:130%;transition:left .7s}
[data-testid=stAppViewContainer]::before{content:"";position:fixed;inset:-100px;pointer-events:none;opacity:.09;background:url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI4NiIgaGVpZ2h0PSIxMDAiIGZpbGw9Im5vbmUiIHN0cm9rZT0iIzc0QjdBNSI+PHBhdGggZD0iTTQzIDAgODYgMjV2NTBMNDMgMTAwIDAgNzVWMjVaIi8+PC9zdmc+");animation:drift 30s linear infinite}
@keyframes drift{to{transform:translate(86px,100px)}}
.tile{transition:transform .35s,background .35s,border-color .35s}
[data-testid=stColumn]:has(.tile):hover .tile{transform:translateY(-8px);background:#1B2622;border-color:#74B7A5}
.tile img{transition:transform .5s}
[data-testid=stColumn]:has(.tile):hover .tile img{transform:scale(1.12) rotate(-3deg)}
.hero,h2{animation:rise .9s ease-out both}
@keyframes rise{from{opacity:0;transform:translateY(24px)}}
.mark{display:inline-block;animation:glow 4s ease-in-out infinite alternate}
@keyframes glow{to{text-shadow:0 0 18px #74B7A5}}
h1 a,h2 a,h3 a{display:none!important}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style>"""

def _img(svg):
    return f'<img class="art" alt="" src="data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}">'

def hero_art():
    """Specimen disc, leaf venation and gene filaments (after the references)."""
    strands = "".join(
        f'<path d="M{250+i*5} 0 C{80+i*9} 170,{520-i*8} 300,{270+i*3} 600"/>' for i in range(14))
    veins = "".join(
        f'<path d="M300 {y} q{s*70} -20 {s*(150-abs(y-300)//2)} -75"/>'
        for y in range(210, 430, 36) for s in (-1, 1))
    cells = "".join(
        f'<circle cx="{300+205*math.cos(a/3):.0f}" cy="{300+205*math.sin(a/3):.0f}" r="{4+a%4*3}"/>'
        for a in range(19))
    return _img(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" fill="none">
<style>.s{{animation:b 9s ease-in-out infinite alternate}}@keyframes b{{to{{transform:translateY(-12px)}}}}
.f path{{stroke-dasharray:40 8;animation:flow 3s linear infinite}}@keyframes flow{{to{{stroke-dashoffset:-96}}}}
.v path{{stroke-dasharray:500;animation:draw 3s ease-out both}}@keyframes draw{{from{{stroke-dashoffset:500}}}}
.r{{transform-origin:300px 300px;animation:spin 60s linear infinite}}@keyframes spin{{to{{transform:rotate(360deg)}}}}
.p{{animation:pulse 2.5s ease-in-out infinite alternate}}@keyframes pulse{{to{{stroke-width:7;opacity:.4}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><radialGradient id="g" cx=".65" cy=".3"><stop stop-color="#59655f"/><stop offset="1" stop-color="#111514"/></radialGradient></defs>
<circle cx="300" cy="300" r="180" fill="url(#g)"/>
<circle class="r" cx="300" cy="300" r="250" stroke="#F1F0E9" opacity=".25" stroke-dasharray="3 8"/>
<g class="s"><g class="f" stroke="#C8B99B" opacity=".65">{strands}</g></g>
<g class="v" stroke="#F1F0E9" opacity=".7" stroke-width="1.3"><path d="M300 160V500"/>{veins}</g>
<g stroke="#74B7A5"><g class="r">{cells}</g><circle class="p" cx="375" cy="245" r="38" stroke-width="2"/><path d="M413 245H560V180"/></g></svg>''')

def motif(kind):
    shapes = {
        "eye": "".join(f'<circle cx="100" cy="50" r="{r}"/>' for r in (8, 20, 34, 46)) + '<path d="M108 48Q140 20 190 25M108 52Q145 75 185 90"/>',
        "leaf": '<path d="M10 80Q70 0 190 15Q140 100 10 80ZM10 80L160 30M55 66L70 30M95 52L120 24M70 62L110 76"/>',
        "wave": '<path d="M0 50H50L62 20L78 85L92 35L104 50H200"/>',
        "data": "".join(f'<path d="M{15+i*22} 95V{85-(i*37)%70}"/>' for i in range(9)),
    }
    return _img(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 100" fill="none" stroke="#74B7A5" stroke-width="1.5"><style>*{{stroke-dasharray:400;animation:d 5s ease-in-out infinite alternate}}svg{{animation:none}}@keyframes d{{0%{{stroke-dashoffset:400}}60%,100%{{stroke-dashoffset:0}}}}@media(prefers-reduced-motion:reduce){{*{{animation:none}}}}</style>{shapes[kind]}</svg>')
