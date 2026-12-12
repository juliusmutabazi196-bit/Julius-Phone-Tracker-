import os, json, random, string, time
from flask import Flask, request, jsonify, render_template_string
from datetime import datetime

app = Flask(__name__)
DB = "phones.json"

def load():
    try:
        with open(DB) as f: return json.load(f)
    except: return {}

def save(d):
    with open(DB, "w") as f: json.dump(d, f)

def new_serial():
    return "JUL-" + "".join(random.choices(string.ascii_uppercase+string.digits, k=7))

def new_code():
    return str(random.randint(100,999))

HTML = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Julius Phone Tracker</title><style>
body{font-family:Arial;background:#0f172a;color:white;text-align:center;padding:20px}
.card{background:#1e293b;padding:20px;border-radius:15px;max-width:420px;margin:15px auto}
input{width:90%;padding:13px;margin:8px 0;border-radius:10px;border:none;font-size:18px;text-align:center}
button{width:95%;padding:14px;margin:6px 0;border:none;border-radius:10px;font-size:17px;font-weight:bold;cursor:pointer}
.green{background:#22c55e;color:white}.blue{background:#3b82f6;color:white}.orange{background:#f59e0b}
.big{font-size:28px;font-weight:bold;color:#4ade80}.box{background:#0f172a;padding:12px;border-radius:10px;margin:10px 0}
</style></head><body>
<h2>📍 JULIUS PHONE TRACKER</h2><p>Cloud Tracking - Track From Any Phone</p>

<div class="card"><h3>📱 1. REGISTER THIS PHONE</h3>
<input id="owner" placeholder="Owner Name - e.g. Julius"><input id="model" placeholder="Phone Model - e.g. Tecno Spark">
<button class="green" onclick="reg()">Register This Phone</button>
<div id="regResult"></div>
<button class="blue" onclick="share()">📍 Share My Live Location Now</button>
<div id="locMsg"></div></div>

<div class="card"><h3>🔍 2. TRACK A PHONE</h3>
<input id="code" placeholder="Enter 3-Digit Code - e.g. 123" maxlength="3">
<button class="orange" onclick="track('code')">Track By 3-Digit Code</button>
<input id="serial" placeholder="Or Enter Serial - e.g. JUL-XXXXXXX">
<button class="blue" onclick="track('serial')">Track By Serial</button>
<div id="trackResult"></div></div>

<script>
let mySerial="", myCode="";
async function reg(){
 let owner=document.getElementById('owner').value||'Owner';
 let model=document.getElementById('model').value||'Phone';
 let r=await fetch('/api/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({owner,model})});
 let d=await r.json(); mySerial=d.serial; myCode=d.code;
 document.getElementById('regResult').innerHTML='<div class="box">✅ REGISTERED!<br><span class="big">Code: '+d.code+'</span><br>Serial: '+d.serial+'<br>Owner: '+d.owner+'<br><b>WRITE THIS CODE DOWN!</b></div>';
}
async function share(){
 if(!mySerial){alert('Register first!');return;}
 navigator.geolocation.getCurrentPosition(async p=>{
  let r=await fetch('/api/location',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({serial:mySerial,lat:p.coords.latitude,lng:p.coords.longitude})});
  document.getElementById('locMsg').innerHTML='✅ Location Shared! '+p.coords.latitude.toFixed(5)+', '+p.coords.longitude.toFixed(5);
 },()=>alert('Turn ON Location!'));
}
async function track(type){
 let val = type=='code' ? document.getElementById('code').value : document.getElementById('serial').value;
 let r=await fetch('/api/track?'+type+'='+val); let d=await r.json();
 if(d.error){document.getElementById('trackResult').innerHTML='<div class="box" style="color:#f87171">❌ '+d.error+'</div>';return;}
 let map='https://www.google.com/maps?q='+d.lat+','+d.lng;
 document.getElementById('trackResult').innerHTML='<div class="box">✅ FOUND!<br>Owner: '+d.owner+'<br>Model: '+d.model+'<br>Serial: '+d.serial+'<br>Code: '+d.code+'<br>Last Seen: '+d.last_seen+'<br>Lat: '+d.lat+'<br>Lng: '+d.lng+'<br><br><a href="'+map+'" target="_blank" style="color:#4ade80;font-size:20px">📍 OPEN IN GOOGLE MAPS</a><br><br><b>Note: If phone is OFF, this is LAST location.</b></div>';
}
</script></body></html>
"""

@app.route("/")
def home(): return render_template_string(HTML)

@app.route("/api/register", methods=["POST"])
def register():
    d = load(); data = request.json
    serial = new_serial(); code = new_code()
    # ensure code unique
    while any(v["code"]==code for v in d.values()): code = new_code()
    d[serial] = {"serial":serial,"code":code,"owner":data.get("owner","Owner"),"model":data.get("model","Phone"),"lat":0,"lng":0,"last_seen":"Never - Not shared yet"}
    save(d); return jsonify(d[serial])

@app.route("/api/location", methods=["POST"])
def loc():
    d = load(); data = request.json; s = data.get("serial")
    if s in d:
        d[s]["lat"]=data.get("lat",0); d[s]["lng"]=data.get("lng",0)
        d[s]["last_seen"]=datetime.now().strftime("%d %b %Y %I:%M %p")
        save(d); return jsonify({"ok":True})
    return jsonify({"error":"Not found"}),404

@app.route("/api/track")
def track():
    d = load()
    code = request.args.get("code"); serial = request.args.get("serial")
    for v in d.values():
        if code and v["code"]==code: return jsonify(v)
        if serial and v["serial"].upper()==serial.upper(): return jsonify(v)
    return jsonify({"error":"3-digit code / Serial not found. Register that phone first."}),404

@app.route("/api/all")
def all_phones(): return jsonify(load())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",10000)))