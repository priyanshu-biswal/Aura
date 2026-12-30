"""Opening animation, spoken greeting, guided tour and cursor light."""
import base64, json
from pathlib import Path
from aura import assist

JS = r"""
(()=>{const doc=document,el=(t,css,p,txt)=>{const e=doc.createElement(t);e.style.cssText=css;if(txt)e.textContent=txt;(p||doc.body).appendChild(e);return e};
const still=matchMedia('(prefers-reduced-motion: reduce)').matches,anim=(e,f,o)=>still?null:e.animate(f,o);
const glow=el('div','position:fixed;left:-400px;top:0;width:360px;height:360px;margin:-180px 0 0 -180px;border-radius:50%;pointer-events:none;z-index:2;background:radial-gradient(circle,#74B7A526,transparent 65%);transition:transform .15s ease-out');
doc.addEventListener('mousemove',e=>glow.style.transform=`translate(${e.clientX+400}px,${e.clientY}px)`);
const speak=(t,done)=>{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t);u.lang='en-IN';u.rate=.93;u.pitch=.95;const vs=speechSynthesis.getVoices();const v=['Prabhat','Ryan','Guy','Ravi','UK English Male','David'].map(n=>vs.find(x=>x.name.includes(n))).find(Boolean);if(v){u.voice=v;u.lang=v.lang}let fired=false;const end=()=>{if(!fired){fired=true;done&&done()}};u.onend=end;u.onerror=end;speechSynthesis.speak(u);if(done)setTimeout(end,t.length*100+3000);window.__u=u};
const en=e=>{const w=doc.createTreeWalker(e,4);let n,s='';while(n=w.nextNode())s+=n._en||n.nodeValue;return s.trim()};
const go=p=>{const b=[...doc.querySelectorAll('.stButton button')].find(b=>en(b)===p);b&&b.click()};
const play=touring=>{const clips=window.__auraClips||[];if(!clips.length)return;speechSynthesis.cancel();const a=new Audio(clips[0]);let n=0,timers=[];
const stop=el('button','position:fixed;left:22px;bottom:22px;z-index:999999;padding:12px 20px;border-radius:30px;border:1px solid #C8B99B;background:#141817;color:#F1F0E9;cursor:pointer',null,touring?'Stop tour':'Stop narration');
const end=()=>{a.pause();timers.forEach(clearTimeout);stop.remove()};stop.onclick=end;
a.onended=()=>{if(++n<clips.length){a.src=clips[n];a.play()}else end()};
if(touring){go('Command');[[6.2,'Scan lab'],[13.5,'Converse'],[17.5,'Voice'],[20.7,'Camera'],[24.1,'Research'],[27.9,'Command']].forEach(([t,p])=>timers.push(setTimeout(()=>go(p),t*1000)))}
a.play().catch(end)};
const sfx=()=>{const A=window.AudioContext||window.webkitAudioContext;if(!A)return;const c=new A(),out=c.createGain();out.gain.value=.5;out.connect(c.destination);
const note=(f,at,len,vol,type='sine',to)=>{const o=c.createOscillator(),g=c.createGain(),t=c.currentTime+at;o.type=type;o.frequency.setValueAtTime(f,t);if(to)o.frequency.exponentialRampToValueAtTime(to,t+len);g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(vol,t+(to?len*.8:.03));g.gain.exponentialRampToValueAtTime(.0001,t+len);o.connect(g);g.connect(out);o.start(t);o.stop(t+len)};
note(55,0,1.6,.35,'sawtooth',220);note(220,0,1.6,.2,'sine',880);
[523.25,659.25,783.99,1046.5].forEach((f,i)=>{note(f,.6+i*.22,1.4,.25);note(f*2,.6+i*.22,.7,.07,'triangle')});
[130.81,261.63,392,587.33].forEach(f=>note(f,1.7,2.6,.14))};
const show=()=>{const s=el('div','position:fixed;inset:0;z-index:1000000;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;background:radial-gradient(circle at 50% 40%,#1B2a25,#0B0D0D 70%);color:#F1F0E9;font-family:Manrope,sans-serif;text-align:center');
const stage=el('div','position:relative;width:240px;height:240px',s);
[0,26,52,78].forEach((d,i)=>{const r=el('div',`position:absolute;inset:${d}px;border-radius:50%;border:2px solid transparent;border-top-color:${i%2?'#C8B99B':'#74B7A5'};border-bottom-color:${i%2?'#C8B99B':'#74B7A5'}`,stage);anim(r,[{transform:'rotate(0) scale(.2)',opacity:0},{opacity:1,offset:.2},{transform:`rotate(${i%2?-360:360}deg) scale(1)`,opacity:1}],{duration:1800+i*300,easing:'cubic-bezier(.2,.8,.2,1)'});anim(r,[{rotate:'0deg'},{rotate:i%2?'-360deg':'360deg'}],{duration:6000+i*2000,iterations:Infinity})});
const word=el('div',"font:400 clamp(4rem,13vw,9rem) 'Instrument Serif',serif;letter-spacing:.22em;padding-left:.22em",s);
[...'AURA'].forEach((c,i)=>anim(el('span','display:inline-block',word,c),[{opacity:0,transform:'translateY(60px)',filter:'blur(14px)'},{opacity:1,transform:'none',filter:'blur(0)'}],{duration:900,delay:600+i*220,fill:'backwards'}));
const tag=el('div','letter-spacing:.3em;text-transform:uppercase;font-size:12px;color:#929A94',s,'See beyond symptoms. Discover what matters.');anim(tag,[{opacity:0},{opacity:1}],{duration:900,delay:1700,fill:'backwards'});
const row=el('div','display:flex;flex-wrap:wrap;justify-content:center;gap:14px;margin-top:14px',s);
const close=()=>{const a=anim(s,[{opacity:1,transform:'scale(1)'},{opacity:0,transform:'scale(1.15)'}],{duration:700,fill:'forwards'});a?a.onfinish=()=>s.remove():s.remove()};
const hour=new Date().getHours(),hello=(hour<12?'Good morning':hour<17?'Good afternoon':'Good evening')+'. Welcome to AURA.';
const button=(name,fill,fn)=>{const b=el('button',`padding:14px 28px;border-radius:40px;border:1px solid #74B7A5;cursor:pointer;font-weight:700;background:${fill?'#74B7A5':'transparent'};color:${fill?'#07100D':'#F1F0E9'}`,row,name);b.onclick=()=>{close();fn()};anim(b,[{opacity:0,transform:'translateY(20px)'},{opacity:1,transform:'none'}],{duration:600,delay:2100,fill:'backwards'})};
button('Enter AURA',true,()=>play(false));
button('Start guided tour',false,()=>play(true));
};
const gate=el('button','position:fixed;inset:0;z-index:1000001;width:100%;border:0;cursor:pointer;background:#0B0D0D;color:#74B7A5;font:600 14px Manrope,sans-serif;letter-spacing:.35em;text-transform:uppercase',null,'Click to begin');
anim(gate,[{opacity:1},{opacity:.6}],{duration:1200,direction:'alternate',iterations:Infinity});
gate.onclick=()=>{gate.remove();show();sfx()};
})();
"""

def mount():
    media = Path(__file__).resolve().parent.parent / "media"
    clips = ["data:audio/mpeg;base64," + base64.b64encode(f.read_bytes()).decode()
             for f in (media / "intro.mp3", media / "more.mp3") if f.exists()]
    js = json.dumps(JS).replace("</", "<\\/")
    assist._frame(f"const p=window.parent;p.__auraClips={json.dumps(clips)};if(!p.__auraIntro){{p.__auraIntro=1;const s=p.document.createElement('script');s.textContent={js};p.document.body.appendChild(s)}}")
