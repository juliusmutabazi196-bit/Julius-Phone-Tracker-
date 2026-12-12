import os, json, random, string
from flask import Flask, request, jsonify, render_template_string
from datetime import datetime

app = Flask(__name__)
DB = "phones.json"
MOMO_NUMBER = "0794685901"
MOMO_NAME = "JULIUS"
PRICE = "1,000 UGX"

def load():
    try:
        with open(DB) as f: return json.load(f)
    except: return {}
def save(d):
    with open(DB, "w") as f: json.dump(d, f)
def new_serial(): return "JUL-" + "".join(random.choices(string.ascii_uppercase+string.digits, k=7))
def new_code(): return str(random.randint(100,999))

HTML = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Julius Phone Tracker</title>
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#0f172a">
<style>
body{font-family:Arial;background:#0f172a;color:white;text-align:center;padding:20px}
.card{background:#1e293b;padding:20px;border-radius:15px;max-width:420px;margin:15px auto}
input{width:90%;padding:13px;margin:8px 0;border-radius:10px;border:none;font-size:18px;text-align:center}
button{width:95%;padding:14px;margin:6px 0;border:none;border-radius:10px;font-size:17px;font-weight:bold;cursor:pointer}
.green{background:#22c55e;color:white}.blue{background:#3b82f6;color:white}.orange{background:#f59e0b}.yellow{background:#eab308;color:black}
.big{font-size:28px;font-weight:bold;color:#4ade80}.box{background:#0f172a;padding:12px;border-radius:10px;margin:10px 0}
</style></head><body>
<h2>📍 JULIUS PHONE TRACKER</h2><p>🎁 1st Track FREE - Then 1,000 UGX Per Track</p>

<div class="card"><button class="blue" id="installBtn" style="display:none" onclick="installApp()">⬇️ DOWNLOAD AS APP</button>
<p style="font-size:13px;color:#94a3b8">In Chrome Menu ⋮ → Add to Home Screen to install as Web App</p></div>

<div class="card"><h3>📱 1. REGISTER THIS PHONE - FREE</h3>
<input id="owner" placeholder="Owner Name"><input id="model" placeholder="Phone Model">
<button class="green" onclick="reg()">Register This Phone</button>
<div id="regResult"></div>
<div id="autoStatus" style="color:#facc15;font-weight:bold"></div>
<button class="blue" onclick="share()">📍 Share My Live Location Now</button>
<div id="locMsg"></div></div>

<div class="card"><h3>🔍 2. TRACK A PHONE</h3>
<p id="trialMsg" style="color:#4ade80;font-weight:bold">🎁 You have 1 FREE Trial Track Left!</p>
<input id="code" placeholder="Enter 3-Digit Code" maxlength="3">
<button class="orange" onclick="track('code')">Track By 3-Digit Code</button>
<input id="serial" placeholder="Or Enter Serial">
<button class="blue" onclick="track('serial')">Track By Serial</button>
<div id="trackResult"></div></div>

<div class="card" id="payCard" style="display:none;border:2px solid #eab308">
<div style="font-size:50px">🔒</div><h3>PAY 1,000 UGX FOR THIS TRACK</h3>
<p>Your FREE trial is finished.<br><b>Every Track Costs <span style="color:#4ade80">1,000 UGX</span></b></p>
<div class="box" style="text-align:left">
<b>STEP 1:</b> MTN MoMo → Send Money<br>
<b>To:</b> <span style="color:#4ade80;font-size:20px">__MOMO__</span> (__NAME__)<br>
<b>Amount:</b> __PRICE__<br>
<b>Reason:</b> Tracker<br><br>
<b>STEP 2:</b> Enter Transaction ID:
</div>
<input id="momoNum" placeholder="Your MoMo Number">
<input id="transId" placeholder="MTN Transaction ID">
<button class="yellow" onclick="unlock()">✅ I HAVE PAID 1,000 - UNLOCK THIS TRACK</button>
<div id="payMsg"></div>
</div>

<script>
let deferredPrompt=null;
window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();deferredPrompt=e;document.getElementById('installBtn').style.display='block';});
async function installApp(){ if(deferredPrompt){deferredPrompt.prompt(); await deferredPrompt.userChoice; deferredPrompt=null;} else {alert('Tap Chrome Menu ⋮ → Add to Home Screen');} }
if('serviceWorker' in navigator){ navigator.serviceWorker.register('/sw.js'); }

window.onload = function(){
  let s=localStorage.getItem('julius_serial'); let c=localStorage.getItem('julius_code');
  updateTrialMsg();
  let tracks=parseInt(localStorage.getItem('track_count')||'0');
  let paidOne=localStorage.getItem('paid_one_track');
  if(tracks>=1 && paidOne!=='yes'){ document.getElementById('payCard').style.display='block'; }
  if(s && c){
    document.getElementById('regResult').innerHTML='<div class="box">✅ ALREADY REGISTERED!<br><span class="big">Code: '+c+'</span><br>Serial: '+s+'<br><b>Same Code Forever!</b></div>';
    updateLastActive();
    startAutoShare();
  }
};
function updateTrialMsg(){
  let tracks=parseInt(localStorage.getItem('track_count')||'0');
  let paidOne=localStorage.getItem('paid_one_track');
  if(tracks==0){ document.getElementById('trialMsg').innerHTML='🎁 You have 1 FREE Trial Track Left!'; }
  else if(paidOne=='yes'){ document.getElementById('trialMsg').innerHTML='✅ Paid For 1 Track - You Can Track Now!'; }
  else { document.getElementById('trialMsg').innerHTML='🔒 Pay 1,000 UGX For Each Track'; }
}
async function updateLastActive(){
  let mySerial=localStorage.getItem('julius_serial'); if(!mySerial) return;
  await fetch('/api/active',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({serial:mySerial})});
}
async function unlock(){
  let num=document.getElementById('momoNum').value.trim(); let tid=document.getElementById('transId').value.trim();
  if(num.length<10 || tid.length<5){ document.getElementById('payMsg').innerHTML='<div class="box" style="color:#f87171">❌ Enter MoMo Number + Transaction ID</div>'; return; }
  await fetch('/api/pay',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({momo:num,trans:tid})});
  localStorage.setItem('paid_one_track','yes');
  document.getElementById('payCard').style.display='none'; updateTrialMsg();
  alert('✅ Paid 1,000! You can now TRACK ONE TIME. After that, you pay again.');
}
function startAutoShare(){
  document.getElementById('autoStatus').innerHTML='🟢 AUTO-SHARE ON - Sending location every 30 sec while App is OPEN...';
  share(); setInterval(share,30000);
}
async function reg(){
  let savedSerial=localStorage.getItem('julius_serial'); let savedCode=localStorage.getItem('julius_code');
  if(savedSerial && savedCode){
    document.getElementById('regResult').innerHTML='<div class="box">✅ ALREADY REGISTERED!<br><span class="big">Code: '+savedCode+'</span><br>Serial: '+savedSerial+'<br><b>Same Code As Before - Not Changed!</b></div>';
    updateLastActive(); startAutoShare(); return;
  }
  let owner=document.getElementById('owner').value||'Owner'; let model=document.getElementById('model').value||'Phone';
  let r=await fetch('/api/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({owner,model})});
  let d=await r.json();
  localStorage.setItem('julius_serial',d.serial); localStorage.setItem('julius_code',d.code); localStorage.setItem('julius_owner',d.owner);
  document.getElementById('regResult').innerHTML='<div class="box">✅ REGISTERED FIRST TIME!<br><span class="big">Code: '+d.code+'</span><br>Serial: '+d.serial+'<br><b>Write This Code Down! It Will Never Change.</b></div>';
  updateLastActive(); startAutoShare();
}
async function share(){
  let mySerial=localStorage.getItem('julius_serial'); if(!mySerial) return;
  navigator.geolocation.getCurrentPosition(async p=>{
    await fetch('/api/location',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({serial:mySerial,lat:p.coords.latitude,lng:p.coords.longitude})});
    document.getElementById('locMsg').innerHTML='✅ Location Shared! '+new Date().toLocaleTimeString()+' - '+p.coords.latitude.toFixed(5)+', '+p.coords.longitude.toFixed(5);
  },()=>{document.getElementById('locMsg').innerHTML='⚠️ Please Allow Location!';});
}
async function track(type){
  let tracks=parseInt(localStorage.getItem('track_count')||'0');
  let paidOne=localStorage.getItem('paid_one_track');
  let isFreeTrial = (tracks==0);
  if(!isFreeTrial && paidOne!=='yes'){
    document.getElementById('payCard').style.display='block';
    document.getElementById('trackResult').innerHTML='<div class="box" style="color:#f87171">🔒 Pay 1,000 UGX for this track! Pay below to 0794685901.</div>';
    return;
  }
  let val=type=='code'?document.getElementById('code').value:document.getElementById('serial').value;
  let r=await fetch('/api/track?'+type+'='+val); let d=await r.json();
  if(d.error){document.getElementById('trackResult').innerHTML='<div class="box" style="color:#f87171">❌ '+d.error+'</div>';return;}
  localStorage.setItem('track_count', String(tracks+1));
  if(!isFreeTrial){
    localStorage.setItem('paid_one_track','no');
    document.getElementById('momoNum').value=''; document.getElementById('transId').value='';
  }
  setTimeout(()=>{ document.getElementById('payCard').style.display='block'; updateTrialMsg(); }, 1000);
  updateTrialMsg();
  let map='https://www.google.com/maps?q='+d.lat+','+d.lng;
  let note = isFreeTrial ? '<br><br><b style="color:#facc15">🎁 Free Trial Used! Next Track = Pay 1,000 UGX</b>' : '<br><br><b style="color:#facc15">✅ 1,000 UGX Used For This Track! Next Track = Pay 1,000 UGX Again</b>';
  document.getElementById('trackResult').innerHTML='<div class="box">✅ FOUND!<br>Owner: '+d.owner+'<br>Model: '+d.model+'<br>Serial: '+d.serial+'<br>Code: '+d.code+'<br>Last Seen Active: '+d.last_seen+'<br>Lat: '+d.lat+'<br>Lng: '+d.lng+'<br><br><a href="'+map+'" target="_blank" style="color:#4ade80;font-size:20px">📍 OPEN IN GOOGLE MAPS</a>'+note+'</div>';
}
</script></body></html>
""".replace("__PRICE__", PRICE).replace("__MOMO__", MOMO_NUMBER).replace("__NAME__", MOMO_NAME)

MANIFEST = {"name":"Julius Phone Tracker","short_name":"Tracker","start_url":"/","display":"standalone","background_color":"#0f172a","theme_color":"#0f172a","icons":[{"src":"https://cdn-icons-png.flaticon.com/512/484/484167.png","sizes":"512x512","type":"image/png"}]}
SW = "self.addEventListener('fetch',e=>{e.respondWith(fetch(e.request).catch(()=>caches.match(e.request)))});"

@app.route("/")
def home(): return render_template_string(HTML)
@app.route("/manifest.json")
def manifest(): return jsonify(MANIFEST)
@app.route("/sw.js")
def sw(): return SW, 200, {"Content-Type":"application/javascript"}
@app.route("/api/pay", methods=["POST"])
def pay():
    data=request.json
    try:
        with open("payments.json","a") as f: f.write(json.dumps({"momo":data.get("momo"),"trans":data.get("trans"),"time":datetime.now().strftime("%d %b %Y %I:%M %p")})+"\\n")
    except: pass
    return jsonify({"ok":True})
@app.route("/api/register", methods=["POST"])
def register():
    d=load(); data=request.json; serial=new_serial(); code=new_code()
    while any(v["code"]==code for v in d.values()): code=new_code()
    d[serial]={"serial":serial,"code":code,"owner":data.get("owner","Owner"),"model":data.get("model","Phone"),"lat":0,"lng":0,"last_seen":"Never - App Not Opened Yet"}
    save(d); return jsonify(d[serial])
@app.route("/api/location", methods=["POST"])
def loc():
    d=load(); data=request.json; s=data.get("serial")
    if s in d:
        d[s]["lat"]=data.get("lat",0); d[s]["lng"]=data.get("lng",0); d[s]["last_seen"]=datetime.now().strftime("%d %b %Y %I:%M %p")+" - App Opened / Location Shared"; save(d); return jsonify({"ok":True})
    return jsonify({"error":"Not found"}),404
@app.route("/api/active", methods=["POST"])
def active():
    d=load(); data=request.json; s=data.get("serial")
    if s in d:
        d[s]["last_seen"]=datetime.now().strftime("%d %b %Y %I:%M %p")+" - App Opened"; save(d); return jsonify({"ok":True})
    return jsonify({"error":"Not found"}),404
@app.route("/api/track")
def track():
    d=load(); code=request.args.get("code"); serial=request.args.get("serial")
    for v in d.values():
        if code and v["code"]==code: return jsonify(v)
        if serial and v["serial"].upper()==serial.upper(): return jsonify(v)
    return jsonify({"error":"Code / Serial not found. Register that phone first."}),404
@app.route("/api/payments")
def payments():
    try:
        with open("payments.json") as f: return f.read()
    except: return "No payments yet"
@app.route("/api/all")
def all_phones(): return jsonify(load())
if __name__=="__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",10000)))