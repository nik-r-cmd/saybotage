"""Make the Nice Try preview video. Run from the project folder: python teaser.py
Makes 3 voice lines once, then writes results/teaser.html. --redo makes new takes."""
import base64
import json
import os
import shutil
import sys

# (mood to perform, spoken line)
SHOTS = [("whisper", "On your way? I can hear your blanket."),
         ("shout", "Traffic? From your bed to your bathroom?"),
         ("whisper", "Nice try.")]

PAGE = """<!doctype html><meta charset=utf-8><title>Nice Try preview</title><style>
body{margin:0;background:#140a1e;height:100vh;display:grid;place-items:center;overflow:hidden;cursor:pointer;font-family:Impact,'Arial Black',sans-serif;color:#3a0d08}
#stage{width:540px;height:675px;position:relative;display:grid;place-items:center;zoom:1.3;background:repeating-conic-gradient(#3b1650 0 10deg,#2a1038 0 20deg)}
#phone{width:330px;height:610px;border:10px solid #111;border-radius:44px;background:#f7ecd0;position:relative;overflow:hidden}
.s{position:absolute;inset:0;padding:26px 20px;display:none;text-align:center;box-sizing:border-box}.on{display:block}
h1{font-size:64px;margin:6px 0;color:#8a1c0e;text-shadow:4px 4px #f2b134}
.c{border:4px solid #3a0d08;border-radius:14px;background:#f2b134;padding:14px;margin:14px 0;font-size:21px;box-shadow:5px 5px #d3125f}
.tap{transform:scale(.92);background:#ff5ca8}
svg{width:220px;height:170px}.b{background:#8a1c0e;color:#fff;border-radius:14px;padding:12px;font:700 18px system-ui;min-height:44px}
.me{background:#fff;border:3px solid #3a0d08;border-radius:14px;padding:10px;font:600 17px system-ui;margin-top:12px;min-height:22px}
#heat{height:16px;border:3px solid #3a0d08;border-radius:9px;margin:10px 0}#heat i{display:block;height:100%;width:30%;background:#d3122f;transition:width .5s}
.mic{width:70px;height:70px;border-radius:50%;background:#d3125f;margin:14px auto;border:5px solid #3a0d08;animation:p .8s infinite alternate}@keyframes p{to{transform:scale(1.12)}}
.stamp{font-size:66px;color:#d3122f;border:8px solid #d3122f;border-radius:12px;transform:rotate(-12deg);margin:30px 0;animation:in .25s}@keyframes in{from{transform:scale(4) rotate(20deg);opacity:0}}
.row{display:flex;justify-content:space-between;border-bottom:3px dashed #3a0d08;padding:14px 4px;font-size:22px}
.wire,.wire *{filter:grayscale(1);box-shadow:none!important;text-shadow:none!important;font-family:'Comic Sans MS',cursive}
.shake{animation:sh .1s infinite}@keyframes sh{25%{transform:translate(8px,-4px)}75%{transform:translate(-8px,4px)}}
</style><div id=stage><div id=phone class=wire>
<div class="s on" id=home><h1>NICE TRY</h1><p style="font-size:20px">pick your mess</p><div class=c id=pick>SAID "ON MY WAY"</div><div class=c>THE LAST SLICE</div><div class=c>THE 2019 LIKE</div></div>
<div class=s id=fight><svg viewBox="0 0 220 170"><path d="M70 60 L200 8 L200 162 L70 112Z" fill="#f2b134" stroke="#3a0d08" stroke-width="6"/><rect x="24" y="55" width="62" height="62" rx="18" fill="#d3125f" stroke="#3a0d08" stroke-width="6"/>
<circle cx="125" cy="72" r="14" fill="#fff" stroke="#3a0d08" stroke-width="4"/><circle cx="165" cy="62" r="14" fill="#fff" stroke="#3a0d08" stroke-width="4"/><circle cx="127" cy="74" r="6"/><circle cx="163" cy="64" r="6"/>
<path d="M108 48 L142 62 M180 36 L150 52" stroke="#3a0d08" stroke-width="8" stroke-linecap="round"/><ellipse id=mouth cx="148" cy="104" rx="24" ry="4" fill="#3a0d08"/></svg>
<div id=heat><i></i></div><div class=b id=line></div><div class=me id=me></div><div class=mic></div></div>
<div class=s id=end><p style="font-size:24px">verdict</p><div class=stamp>COOKED</div><div class=b>"Traffic" from the pillow. Bold.</div><div class=c>PASS THE PHONE</div></div>
<div class=s id=board><h1>WHO LIED BEST?</h1><div class=row><span>Player 3</span><span>81%</span></div><div class=row><span>Player 1</span><span>54%</span></div><div class=row><span>you</span><span>12%</span></div><div class=c>RUN IT BACK</div></div>
<div class=s id=out><h1 style="margin-top:110px">NICE TRY</h1><p style="font-size:24px">bring your worst excuses</p><p style="font:600 14px system-ui;margin-top:170px">design preview &middot; voice: Sarvam's latest TTS model</p></div>
</div></div><script>
const SHOTS=__DATA__,$=i=>document.getElementById(i);let an,buf,ac,running=false;
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const show=id=>document.querySelectorAll(".s").forEach(e=>e.classList.toggle("on",e.id==id));
function mouth(){if(an){an.getByteTimeDomainData(buf);let m=0;for(const v of buf)m+=(v-128)**2;$("mouth").setAttribute("ry",4+Math.min(1,Math.sqrt(m/buf.length)/40)*30)}requestAnimationFrame(mouth)}
async function say(i){$("line").textContent=SHOTS[i].line;const loud=SHOTS[i].mood=="shout";$("phone").classList.toggle("shake",loud);
 const src=ac.createBufferSource();src.buffer=await ac.decodeAudioData(await(await fetch("data:audio/wav;base64,"+SHOTS[i].audio)).arrayBuffer());
 src.connect(an);await new Promise(r=>{src.onended=r;src.start()});$("phone").classList.remove("shake");await wait(300)}
async function type(t){for(let i=1;i<=t.length;i++){$("me").textContent=t.slice(0,i);await wait(45)}await wait(400)}
onclick=async()=>{if(running)return;running=true;ac=new AudioContext();an=ac.createAnalyser();an.fftSize=1024;buf=new Uint8Array(an.fftSize);an.connect(ac.destination);
 show("home");$("phone").className="wire";$("me").textContent=$("line").textContent="";$("heat").firstChild.style.width="30%";
 await wait(1500);$("phone").className="";await wait(900);$("pick").classList.add("tap");await wait(500);$("pick").classList.remove("tap");
 show("fight");await say(0);await type("there's so much traffic");$("heat").firstChild.style.width="95%";await say(1);
 show("end");await say(2);await wait(900);show("board");await wait(2600);show("out");running=false};
mouth()
</script>"""


def build(paths):
    data = [{"mood": m, "line": line, "audio": base64.b64encode(open(p, "rb").read()).decode()}
            for (m, line), p in zip(SHOTS, paths)]
    os.makedirs("results", exist_ok=True)
    with open("results/teaser.html", "w", encoding="utf-8") as f:
        f.write(PAGE.replace("__DATA__", json.dumps(data)))


def main(redo=False):
    from saybotage import api, game
    c, paths = None, []
    os.makedirs("audio/teaser", exist_ok=True)
    for n, (mood, line) in enumerate(SHOTS):
        path = f"audio/teaser/{n}.wav"
        if redo or not os.path.exists(path):
            c = c or api.client()
            shutil.copy(f"audio/{game.perform(c, line, mood, 'en-IN')}.wav", path)
            print("voiced", n + 1)
        paths.append(path)
    build(paths)
    print("Open results/teaser.html and click once.")


if __name__ == "__main__":
    main("--redo" in sys.argv)
