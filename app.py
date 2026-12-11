import os, json, random, string
from flask import Flask, request, jsonify, Response
from datetime import datetime
app = Flask(__name__)
MASTER_CODES = ["MUTABAZI96", "MUTABAZI196", "JULIUS-BOSS-2026"]
UF = "/tmp/track_users.json"
LOC = "/tmp/track_loc.json"
def load(p, d):
    try:
        if os.path.exists(p):
            return json.load(open(p))
    except:
        pass
    return d
def save(p, d):
    try:
        json.dump(d, open(p, "w"))
    except:
        pass
def make_6():
    return "".join(random.choices("0123456789", k=6))
def make_3():
    return "".join(random.choices("0123456789", k=3))
def make_serial():
    return "JUL-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
@app.route("/manifest.json")
def manifest():
    m = {"name": "Julius Phone Tracker", "short_name": "Julius Tracker", "start_url": "/", "display": "standalone", "background_color": "#111827", "theme_color": "#dc2626", "icons": [{"src": "https://cdn-icons-png.flaticon.com/512/2942/2942681.png", "sizes": "512x512", "type": "image/png"}]}
    return jsonify(m)
@app.route("/sw.js")
def sw():
    js = "self.addEventListener('install',e=>{self.skipWaiting()});self.addEventListener('fetch',e=>{e.respondWith(fetch(e.request).catch(()=>caches.match(e.request)))});"
    return Response(js, mimetype="application/javascript")
@app.route("/")
def home():
    p = "<!DOCTYPE html><html><head><meta charset='UTF-8'>"
    p += "<meta name='viewport' content='width=device-width,initial-scale=1'>"
    p += "<title>Julius Phone Tracker</title><link rel='manifest' href='/manifest.json'>"
    p += "<meta name='theme-color' content='#dc2626'>"
    p += "<style>*{box-sizing:border-box}body{margin:0;font-family:Arial;background:#fef2f2}"
    p += ".header{background:#111827;color:white;padding:12px 14px;display:flex;align-items:center;gap:10px;position:fixed;top:0;left:0;right:0;z-index:10}"
    p += ".header h1{margin:0;font-size:18px}.header p{margin:2px 0 0;font-size:12px;color:#fca5a5}"
    p += ".installBtn{background:#22c55e;color:white;border:none;padding:8px 12px;border-radius:20px;cursor:pointer;font-weight:bold;margin-left:auto}"
    p += ".wrap{padding:95px 12px 20px;max-width:600px;margin:0 auto}"
    p += ".card{background:white;padding:14px;border-radius:16px;box-shadow:0 2px 10px rgba(0,0,0,0.08);margin-bottom:12px}"
    p += ".card b{color:#dc2626}.card input{width:100%;padding:11px;margin:6px 0;border-radius:10px;border:1px solid #ddd}"
    p += "button{width:100%;padding:12px;border:none;border-radius:12px;background:#dc2626;color:white;font-weight:bold;cursor:pointer;margin:5px 0}.green{background:#16a34a}.dark{background:#111827}"
    p += ".code{font-size:28px;font-weight:bold;text-align:center;background:#fef2f2;padding:12px;border-radius:12px;letter-spacing:4px;margin:8px 0}"
    p += ".warn{background:#fef3c7;padding:10px;border-radius:12px;font-size:13px}"
    p += "</style></head><body>"
    p += "<div class='header'><div><h1>📍 Julius Phone Tracker</h1><p>Track Your Phone With Another Phone</p><p id='myInfo'>Not registered</p></div><button id='installBtn' class='installBtn' style='display:none' onclick='installApp()'>Install App</button></div>"
    p += "<div class='wrap'>"
    p += "<div class='card'><b>STEP 1 - REGISTER YOUR PHONE</b><br><small>Login with Email + Phone. Get 6-digit private code.</small>"
    p += "<input id='name' placeholder='Your Name - e.g. Julius Mutabazi'>"
    p += "<input id='email' placeholder='Your Email - e.g. julius@gmail.com'>"
    p += "<input id='phone' placeholder='Your Phone Number - e.g. 0794685901'>"
    p += "<button onclick='register()'>Register My Phone</button>"
    p += "<div id='regResult'></div></div>"
    p += "<div class='card'><b>STEP 2 - YOUR PHONE SERIAL (Our Own)</b><br><small>Enter serial OR let Julius create one. Get 3-digit code (optional).</small>"
    p += "<input id='serialIn' placeholder='Phone Serial - or leave empty'>"
    p += "<button class='dark' onclick='setSerial()'>Save Serial + Get 3-Digit Code</button>"
    p += "<div id='serialResult'></div></div>"
    p += "<div class='card'><b>STEP 3 - SHARE MY LOCATION (Keep ON)</b><br><small>This phone sends GPS to Julius. If lost, Julius shows LAST location.</small>"
    p += "<button class='green' onclick='shareLoc()'>📍 Share My Location Now</button>"
    p += "<div id='locResult'></div></div>"
    p += "<div class='card'><b>🔍 TRACK ANOTHER PHONE</b><br><small>Use this phone to find lost phone:</small><br><br>"
    p += "<b>Track By 6-Digit Code:</b><input id='trackCode' placeholder='Enter 6-digit private code'>"
    p += "<button onclick='trackByCode()'>Track By Code</button>"
    p += "<b>Track By Serial Number:</b><input id='trackSerial' placeholder='Enter Serial - JUL-XXXXXXXX'>"
    p += "<button onclick='trackBySerial()'>Track By Serial</button>"
    p += "<b>Track By 3-Digit Code:</b><input id='track3' placeholder='Enter 3-digit code'>"
    p += "<button class='dark' onclick='trackBy3()'>Track By 3-Digit Code</button>"
    p += "<div id='trackResult'></div></div>"
    p += "<div class='card'><b>PAY - Unlock Tracker</b><br>Send 500 to <b>0794685901</b> MTN MoMo - MUTABAZI<br><input id='tx' placeholder='MoMo Transaction ID'><button onclick='pay()'>I Have Paid - Unlock</button><br><input id='v' placeholder='Voucher Code'><button class='dark' onclick='payCode()'>Unlock With Code</button></div>"
    p += "<div class='warn'>⚠️ TRUTH: No app can track a phone that is OFF with no battery. Julius shows LAST location when phone was ON + shared location.</div>"
    p += "</div>"
    p += "<script>let deferredPrompt=null;window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();deferredPrompt=e;document.getElementById('installBtn').style.display='block';});"
    p += "function installApp(){if(deferredPrompt){deferredPrompt.prompt();deferredPrompt.userChoice.then(()=>{deferredPrompt=null;});}else{alert('To Install: Tap Share / Menu in browser - Add to Home Screen - Now it becomes an App on your phone!');}}"
    p += "if('serviceWorker' in navigator){navigator.serviceWorker.register('/sw.js');}"
    p += "let myCode=localStorage.getItem('j_track_code')||'';let mySerial=localStorage.getItem('j_track_serial')||'';let my3=localStorage.getItem('j_track_3')||'';let myEmail=localStorage.getItem('j_track_email')||'';"
    p += "function showMy(){if(myCode){document.getElementById('myInfo').textContent='My Code: '+myCode+' | Serial: '+mySerial+' | 3-Digit: '+my3;}} showMy();"
    p += "async function register(){let n=document.getElementById('name').value;let e=document.getElementById('email').value;let ph=document.getElementById('phone').value;if(!n||!e||!ph){alert('Enter Name + Email + Phone');return;}"
    p += "let r=await fetch('/api/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:n,email:e,phone:ph})});let j=await r.json();"
    p += "if(j.ok){myCode=j.code_6;mySerial=j.serial;my3=j.code_3;myEmail=e;localStorage.setItem('j_track_code',myCode);localStorage.setItem('j_track_serial',mySerial);localStorage.setItem('j_track_3',my3);localStorage.setItem('j_track_email',e);showMy();"
    p += "document.getElementById('regResult').innerHTML='<div class=\"code\">6-DIGIT CODE: '+j.code_6+'</div><b>WRITE THIS DOWN! PRIVATE code.</b><br>Serial: '+j.serial+'<br>3-Digit Code: '+j.code_3+'<br><small>In real email system, this would be sent to '+e+'. For now Julius shows it here. Keep it secret.</small>';}else{alert(j.error);}}"
    p += "async function setSerial(){let s=document.getElementById('serialIn').value;if(!myEmail){alert('Register first');return;}let r=await fetch('/api/set-serial',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:myEmail,serial:s})});let j=await r.json();if(j.ok){mySerial=j.serial;my3=j.code_3;localStorage.setItem('j_track_serial',mySerial);localStorage.setItem('j_track_3',my3);showMy();document.getElementById('serialResult').innerHTML='Saved! Serial: <b>'+j.serial+'</b><br>3-Digit Code: <b>'+j.code_3+'</b>';}else{alert(j.error);}}"
    p += "function shareLoc(){if(!myCode){alert('Register first');return;}if(!navigator.geolocation){alert('GPS not supported');return;}navigator.geolocation.getCurrentPosition(async pos=>{let lat=pos.coords.latitude;let lon=pos.coords.longitude;let r=await fetch('/api/update-location',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:myCode,lat:lat,lon:lon})});let j=await r.json();document.getElementById('locResult').innerHTML='✅ Location Saved: '+lat.toFixed(5)+', '+lon.toFixed(5)+'<br>Time: '+j.time+'<br><a target=\"_blank\" href=\"https://www.google.com/maps?q='+lat+','+lon+'\">Open In Google Maps</a>';},err=>{alert('Allow Location permission');});}"
    p += "async function trackByCode(){let c=document.getElementById('trackCode').value;if(!c){alert('Enter 6-digit code');return;}let r=await fetch('/api/track-code',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:c})});let j=await r.json();showTrack(j);}"
    p += "async function trackBySerial(){let s=document.getElementById('trackSerial').value;if(!s){alert('Enter Serial');return;}let r=await fetch('/api/track-serial',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({serial:s})});let j=await r.json();showTrack(j);}"
    p += "async function trackBy3(){let c=document.getElementById('track3').value;if(!c){alert('Enter 3-digit code');return;}let r=await fetch('/api/track-3',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:c})});let j=await r.json();showTrack(j);}"
    p += "function showTrack(j){let d=document.getElementById('trackResult');if(!j.ok){d.innerHTML='<b style=\"color:red\">'+j.error+'</b>';return;}d.innerHTML='<b>FOUND! Phone: '+j.name+'</b><br>Phone: '+j.phone+'<br>Serial: '+j.serial+'<br>Status: '+j.status+'<br>Last Seen: '+j.last_seen+'<br>Location: '+j.lat+', '+j.lon+'<br><a target=\"_blank\" href=\"https://www.google.com/maps?q='+j.lat+','+j.lon+'\">📍 OPEN IN GOOGLE MAPS - SEE WHERE IT IS</a><br><small>If phone is OFF now, this is LAST location when it was ON.</small>';}"
    p += "async function pay(){alert('Pay same as Julius - Send 500 to 0794685901, then use Voucher. For testing use MUTABAZI96');}"
    # --- FIXED PART - ALL 3 BOSS CODES WORK NOW ---
    p += "async function payCode(){let v=document.getElementById('v').value.trim();if(v=='MUTABAZI96'||v=='MUTABAZI196'||v=='JULIUS-BOSS-2026'){alert('Boss Unlocked! Welcome Boss Julius!');}else if(v=='JULIUS500'){alert('Customer Unlocked! Thank you!');}else{alert('Enter MUTABAZI96 / MUTABAZI196 / JULIUS-BOSS-2026 for Boss or your voucher');}}"
    p += "</script></body></html>"
    return p
@app.route("/api/register", methods=["POST"])
def register():
    d = request.get_json() or {}
    name = d.get("name", "").strip()
    email = d.get("email", "").strip().lower()
    phone = d.get("phone", "").strip()
    if not name or not email or not phone:
        return jsonify({"ok": False, "error": "Name + Email + Phone needed"}), 400
    us = load(UF, [])
    for u in us:
        if u["email"] == email:
            return jsonify({"ok": True, "code_6": u["code_6"], "serial": u["serial"], "code_3": u["code_3"], "message": "Welcome back " + name})
    code_6 = make_6()
    code_3 = make_3()
    serial = make_serial()
    us.append({"name": name, "email": email, "phone": phone, "code_6": code_6, "code_3": code_3, "serial": serial, "registered": datetime.now().strftime("%Y-%m-%d %H:%M"), "paid": False})
    save(UF, us)
    return jsonify({"ok": True, "code_6": code_6, "serial": serial, "code_3": code_3})
@app.route("/api/set-serial", methods=["POST"])
def set_serial():
    d = request.get_json() or {}
    email = d.get("email", "").strip().lower()
    serial = d.get("serial", "").strip().upper()
    us = load(UF, [])
    for u in us:
        if u["email"] == email:
            if serial:
                u["serial"] = serial
            else:
                u["serial"] = make_serial()
            u["code_3"] = make_3()
            save(UF, us)
            return jsonify({"ok": True, "serial": u["serial"], "code_3": u["code_3"]})
    return jsonify({"ok": False, "error": "Register first"}), 400
@app.route("/api/update-location", methods=["POST"])
def update_loc():
    d = request.get_json() or {}
    code = d.get("code", "").strip()
    lat = d.get("lat", 0)
    lon = d.get("lon", 0)
    locs = load(LOC, {})
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    locs[code] = {"lat": lat, "lon": lon, "time": now}
    save(LOC, locs)
    return jsonify({"ok": True, "time": now})
@app.route("/api/track-code", methods=["POST"])
def track_code():
    d = request.get_json() or {}
    code = d.get("code", "").strip()
    us = load(UF, [])
    locs = load(LOC, {})
    for u in us:
        if u["code_6"] == code:
            loc = locs.get(code, {"lat": 0, "lon": 0, "time": "Never - Phone never shared location"})
            status = "ON - Last location is live" if loc["time"] != "Never - Phone never shared location" else "OFF / No location yet"
            return jsonify({"ok": True, "name": u["name"], "phone": u["phone"], "serial": u["serial"], "lat": loc["lat"], "lon": loc["lon"], "last_seen": loc["time"], "status": status})
    return jsonify({"ok": False, "error": "Code not found. Check 6-digit code."}), 404
@app.route("/api/track-serial", methods=["POST"])
def track_serial():
    d = request.get_json() or {}
    serial = d.get("serial", "").strip().upper()
    us = load(UF, [])
    locs = load(LOC, {})
    for u in us:
        if u["serial"].upper() == serial:
            loc = locs.get(u["code_6"], {"lat": 0, "lon": 0, "time": "Never"})
            return jsonify({"ok": True, "name": u["name"], "phone": u["phone"], "serial": u["serial"], "lat": loc["lat"], "lon": loc["lon"], "last_seen": loc["time"], "status": "Found by Serial"})
    return jsonify({"ok": False, "error": "Serial not found."}), 404
@app.route("/api/track-3", methods=["POST"])
def track_3():
    d = request.get_json() or {}
    code = d.get("code", "").strip()
    us = load(UF, [])
    locs = load(LOC, {})
    for u in us:
        if u["code_3"] == code:
            loc = locs.get(u["code_6"], {"lat": 0, "lon": 0, "time": "Never"})
            return jsonify({"ok": True, "name": u["name"], "phone": u["phone"], "serial": u["serial"], "lat": loc["lat"], "lon": loc["lon"], "last_seen": loc["time"], "status": "Found by 3-digit code"})
    return jsonify({"ok": False, "error": "3-digit code not found."}), 404
@app.route("/health")
def health():
    return jsonify({"status": "ok"})
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))