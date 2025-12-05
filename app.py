from flask import Flask, render_template_string, request, redirect, url_for, flash
from datetime import datetime, timedelta
import requests
import threading
import time
import json

app = Flask(__name__)
app.secret_key = "gtxhamza_secret"

# Global variables (assuming Friend is a dict or simple object for this context)
class Friend:
    def __init__(self, uid, expiry):
        self.uid = uid
        self.expiry = expiry

friends = []
player_info = None
player_info_raw_json = None
ban_info = None
outfit_info = None
ghost_info = None

# Custom template with updated site title
template = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<title>PANEL GTX HAMZA</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
<style>
body {
    font-family: "Cairo", sans-serif;
    background: linear-gradient(135deg, #1e293b 0%, #334155 40%, #e6eefc 100%);
    color: #0b1220;
    min-height: 100vh;
    padding: 36px 0;
    display: flex;
    justify-content: center;
    align-items: flex-start;
}
.container { max-width: 980px; width: 100%; }

/* Header / Title */
.site-title { text-align:center; font-size:3.4rem; font-weight:900; margin-bottom:30px; letter-spacing:1px; }
.site-title .red { color:#ff0055; text-shadow:0 0 12px rgba(255,77,136,0.9); }
.site-title .blue { color:#4dc3ff; text-shadow:0 0 12px rgba(136,227,255,0.9); }
.site-title .panel { color:#ffffff; background: linear-gradient(90deg, #4dc3ff, #1ea9e6); padding: 0 10px; border-radius: 8px; margin-right: 5px; box-shadow: 0 0 10px rgba(77, 195, 255, 0.5); }


/* Card */
.card {
    background: rgba(255,255,255,0.92);
    border-radius: 18px;
    padding: 20px;
    margin-bottom: 20px;
    border: 1px solid rgba(11,18,32,0.06);
    box-shadow: 0 10px 30px rgba(6,12,20,0.12);
    transition: transform .18s ease, box-shadow .18s ease;
}
.card:hover { transform: translateY(-6px); box-shadow: 0 18px 45px rgba(6,12,20,0.18); }

/* Inputs */
.form-control {
    background: #ffffff !important;
    border: 2px solid #e6e9ef;
    color: #061427 !important;
    font-weight: 700;
    border-radius: 12px;
    height: 48px;
}
.form-control::placeholder { color: #7b8793; font-weight:700; }

/* Buttons */
.btn-main {
    background: linear-gradient(90deg,#4dc3ff,#1ea9e6);
    color: #00121a;
    font-weight:900;
    border-radius:12px;
    border: none;
    height:48px;
}
.btn-main:hover { filter:brightness(.95); }

.btn-danger {
    background: linear-gradient(90deg,#ff0055,#cc0044);
    color:#fff;
    font-weight:900;
    border-radius:12px;
    border:none;
    height:48px;
}
.btn-danger:hover { filter:brightness(.95); }

.btn-warning {
    background: linear-gradient(90deg,#ffb74d,#ff8a00);
    color:#081019;
    font-weight:900;
    border-radius:12px;
    border:none;
    height:48px;
}
.btn-warning:hover { filter:brightness(.95); }

/* Player card */
.player-card h4 { font-size:1.4rem; margin-bottom:12px; color:#061427; font-weight:900; }
.player-card ul { list-style:none; padding:0; margin:0 0 10px 0; }
.player-card li { padding:8px 0; border-bottom:1px solid rgba(6,18,40,0.04); display:flex; gap:10px; align-items:center; color:#061427; font-weight:800; }
.player-card p.bio { background:#f7fbff; padding:10px; border-radius:10px; color:#061427; font-weight:700; }

/* Outfit images */
.player-card img.outfit { width:100%; border-radius:14px; margin-top:12px; border:2px solid rgba(77,195,255,0.25); }

/* Raw JSON */
.raw-json-card pre, .ban-card pre, .ghost-card pre { max-height:420px; overflow:auto; background:#fff; color:#061427; padding:14px; border-radius:10px; border:1px solid #e6e9ef; white-space: pre-wrap; }

/* Friends list card */
.friend-row { display:flex; justify-content:space-between; align-items:center; gap:12px; padding:12px; border-radius:12px; background:#fbfdff; border:1px solid #eef3fb; margin-bottom:10px; }
.timer { font-weight:900; color:#061427; background:#f0f7ff; padding:6px 10px; border-radius:8px; border:1px solid #e2eefc; }

/* Alerts styling */
.alert { border-radius:10px; font-weight:800; }

/* Small responsiveness */
@media (max-width: 720px) {
  .site-title { font-size:2.4rem; }
  .form-control { height:44px; }
  .btn-main, .btn-danger, .btn-warning { height:44px; font-size:0.9rem; }
}
</style>
</head>
<body>
<div class="container">

<h1 class="site-title"><span class="panel">PANEL</span> <span class="red">GTX</span> <span class="blue">HAMZA</span></h1>

{% with messages = get_flashed_messages(with_categories=true) %}
{% if messages %}
  {% for category, message in messages %}
    <div class="alert alert-{{ category }} alert-dismissible fade show" role="alert">
      {{ message }}
      <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    </div>
  {% endfor %}
{% endif %}
{% endwith %}

<div class="card">
  <form method="POST" action="{{ url_for('add_friend') }}" class="row g-3">
    <div class="col-md-6"><input type="text" name="uid" class="form-control" placeholder="UID اللاعب" required></div>
    <div class="col-md-3"><input type="number" name="duration" class="form-control" placeholder="المدة بالدقائق (مثال: 30)"></div>
    <div class="col-md-3"><button class="btn btn-main w-100" type="submit">أضف صديق</button></div>
  </form>
</div>

<div class="card">
  <form method="POST" action="{{ url_for('delete_friend_api_direct') }}" class="row g-3">
    <div class="col-md-6"><input type="text" name="uid" class="form-control" placeholder="UID للحذف من API" required></div>
    <div class="col-md-6"><button class="btn btn-danger w-100" type="submit">حذف صديق من API</button></div>
  </form>
</div>

<div class="card">
  <form method="POST" action="{{ url_for('fetch_player') }}" class="row g-3">
    <div class="col-md-6"><input type="text" name="uid" class="form-control" placeholder="UID اللاعب" required></div>
    <div class="col-md-6"><input type="text" name="region" class="form-control" placeholder="Region (me, eu)"></div>
    <div class="col-md-12"><button class="btn btn-main w-100 mt-2" type="submit">جلب معلومات اللاعب</button></div>
  </form>
</div>

{% if player_info %}
<div class="card player-card">
  <h4>معلومات اللاعب: {{ player_info.get('basicinfo', {}).get('nickname', 'غير متاح') }}</h4>
  <ul>
    <li><i class="bi bi-person"></i> UID: {{ player_info.get('basicinfo', {}).get('accountid', 'غير متاح') }}</li>
    <li><i class="bi bi-star"></i> مستوى: {{ player_info.get('basicinfo', {}).get('level', 'غير متاح') }}</li>
    <li><i class="bi bi-award"></i> رتبة: {{ player_info.get('basicinfo', {}).get('rank', 'غير متاح') }}</li>
    <li><i class="bi bi-heart"></i> لايكات: {{ player_info.get('basicinfo', {}).get('liked', 'غير متاح') }}</li>
    <li><i class="bi bi-clock"></i> آخر دخول: {{ player_info.get('basicinfo', {}).get('lastloginat_formatted', 'غير متاح') }}</li>
  </ul>
  <p class="bio"><strong>البايو:</strong> {{ player_info.get('socialinfo', {}).get('signature', 'غير متاح') }}</p>
  <form method="POST" action="{{ url_for('clear_player') }}"><button class="btn btn-danger w-100 mt-2" type="submit">إلغاء عرض المعلومات</button></form>
</div>

<div class="card raw-json-card">
  <h5>البيانات الخام من الـ API</h5>
  <pre>{{ player_info_raw_json }}</pre>
</div>
{% endif %}

<div class="card">
  <form method="POST" action="{{ url_for('ban_check') }}" class="row g-3">
    <div class="col-md-9"><input type="text" name="uid" class="form-control" placeholder="UID لفحص الباند" required></div>
    <div class="col-md-3"><button class="btn btn-warning w-100" type="submit">فحص الباند</button></div>
  </form>
</div>

{% if ban_info %}
<div class="card ban-card">
  <h5>✨ نتيجة فحص الباند</h5>
  <pre>{{ ban_info }}</pre>
</div>
{% endif %}

<div class="card">
  <form method="POST" action="{{ url_for('fetch_outfit') }}" class="row g-3">
    <div class="col-md-9"><input type="text" name="uid" class="form-control" placeholder="UID لعرض Outfit" required></div>
    <div class="col-md-3"><button class="btn btn-main w-100" type="submit">عرض Outfit</button></div>
  </form>
</div>

{% if outfit_info %}
<div class="card player-card">
  <p class="mb-1" style="font-weight:900; color:#061427; text-align:center; font-size:1.5rem;">GTX HAMZA</p>
  <p class="mb-2" style="text-align:center; color:#4dc3ff; font-weight:900;">مع تحيات تيم GTX</p>
  <img class="outfit" src="{{ outfit_info.get('outfit1') }}" alt="Outfit 1">
  <img class="outfit mt-2" src="{{ outfit_info.get('outfit2') }}" alt="Outfit 2">
</div>
{% endif %}

<div class="card">
  <form method="POST" action="{{ url_for('ghost') }}" class="row g-3">
    <div class="col-md-6"><input type="text" name="code" class="form-control" placeholder="code"></div>
    <div class="col-md-6"><input type="text" name="msg" class="form-control" placeholder="الرسالة"></div>
    <div class="col-md-12"><button class="btn btn-main w-100 mt-2" type="submit">تشغيل Ghost</button></div>
  </form>
</div>

{% if ghost_info %}
<div class="card ghost-card">
  <h5>Ghost Result</h5>
  <pre>{{ ghost_info }}</pre>
</div>
{% endif %}

<h5 class="text-center mt-3 mb-2" style="color:#061427; font-weight:900;">أصدقاؤك في البوت</h5>
{% for friend in friends %}
  <div class="friend-row">
    <div>
      <div style="font-weight:900; color:#061427;">UID: {{ friend.uid }}</div>
      <small style="color:#405060;">ينتهي: {{ friend.expiry.strftime('%d/%m/%Y %H:%M:%S') }}</small>
    </div>
    <div style="display:flex; gap:8px; align-items:center;">
      <div id="timer{{ loop.index0 }}" class="timer">...</div>
      <a href="{{ url_for('delete_friend', uid=friend.uid) }}" class="btn btn-danger btn-sm">حذف محلي</a>
      <a href="{{ url_for('remove_friend', uid=friend.uid) }}" class="btn btn-warning btn-sm">حذف من API</a>
    </div>
  </div>
{% endfor %}

</div>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
<script>
{% for friend in friends %}
var expiry{{ loop.index0 }} = new Date("{{ friend.expiry.isoformat() }}").getTime();
var timerEl{{ loop.index0 }} = document.getElementById("timer{{ loop.index0 }}");
function updateTimer{{ loop.index0 }}(){
    var now = new Date().getTime();
    var dist = expiry{{ loop.index0 }} - now;
    if(dist <= 0){
        timerEl{{ loop.index0 }}.innerText = "انتهى";
        timerEl{{ loop.index0 }}.style.background = "#ffd8d8";
    } else {
        var m = Math.floor((dist % (1000*60*60)) / (1000*60));
        var s = Math.floor((dist % (1000*60)) / 1000);
        timerEl{{ loop.index0 }}.innerText = m + "د " + s + "ث";
        if(dist < 60000) timerEl{{ loop.index0 }}.style.background = "#ffd8d8";
    }
}
updateTimer{{ loop.index0 }}();
setInterval(updateTimer{{ loop.index0 }}, 1000);
{% endfor %}
</script>

</body>
</html>
"""

# --- helper functions ---
def delete_after_duration(uid, duration_minutes):
    time.sleep(duration_minutes * 60)
    global friends
    # Using a simple comparison for uid since we changed friends to hold dicts for simplicity in the list
    friends = [f for f in friends if f['uid'] != uid]

def format_timestamp(ts):
    try:
        if len(str(ts)) > 10:
            ts = int(ts) / 1000
        return datetime.fromtimestamp(int(ts)).strftime("%d/%m/%Y %H:%M:%S")
    except:
        return str(ts)

# --- routes ---
@app.route("/")
def index():
    now = datetime.now()
    global friends
    # remove expired
    # Note: If 'friends' contains dicts/objects, this needs to check the 'expiry' key/attribute correctly.
    # Assuming 'friends' structure is fixed to contain {'uid': str, 'expiry': datetime}
    friends = [f for f in friends if f.get('expiry') > now if isinstance(f, dict) and 'expiry' in f]
    
    # Simple struct for rendering convenience if not using a class
    class FriendObj:
        def __init__(self, uid, expiry):
            self.uid = uid
            self.expiry = expiry

    friends_for_template = [FriendObj(f['uid'], f['expiry']) for f in friends if isinstance(f, dict) and 'uid' in f and 'expiry' in f]

    return render_template_string(template,
                                  friends=friends_for_template,
                                  player_info=player_info,
                                  player_info_raw_json=player_info_raw_json,
                                  ban_info=ban_info,
                                  outfit_info=outfit_info,
                                  ghost_info=ghost_info)

@app.route("/add_friend", methods=["POST"])
def add_friend():
    uid = request.form.get("uid")
    duration = request.form.get("duration")
    
    try:
        # Ensuring duration is treated as an int for calculation
        duration_minutes = int(duration) if duration else 0
        if duration_minutes <= 0:
            expiry = datetime.now() + timedelta(minutes=1) # Default short expiry if no duration or invalid
        else:
            expiry = datetime.now() + timedelta(minutes=duration_minutes)
    except ValueError:
        flash("المدة المدخلة غير صحيحة", "warning")
        return redirect(url_for("index"))
    
    # call add friend API (best-effort)
    api_url = f"https://danger-add-friend.vercel.app/adding_friend?uid=4084054630&password=AB69EBAD9D246EA1FE8DAA453EADB8D7CB297FE711114C749883D74A2F0F5037&friend_uid={uid}"
    try:
        requests.get(api_url, timeout=8)
    except Exception as e:
        flash(f"حدث خطأ أثناء الاتصال بـ API لإضافة الصديق: {e}", "danger")
        return redirect(url_for("index"))

    global friends
    if duration_minutes > 0:
        # Check if already added to avoid duplicates if possible, though logic relies on timer
        if not any(f.get('uid') == uid for f in friends):
            friends.append({"uid": uid, "expiry": expiry})
            threading.Thread(target=delete_after_duration, args=(uid, duration_minutes), daemon=True).start()
    
    flash(f"تمت إضافة UID {uid} بنجاح!", "success")
    return redirect(url_for("index"))

@app.route("/delete_friend_api_direct", methods=["POST"])
def delete_friend_api_direct():
    uid = request.form.get("uid")
    api_url = f"https://danger-add-friend.vercel.app/remove_friend?uid=4084054630&password=AB69EBAD9D246EA1FE8DAA453EADB8D7CB297FE711114C749883D74A2F0F5037&friend_uid={uid}"
    try:
        requests.get(api_url, timeout=8)
        flash(f"تم حذف UID {uid} من الـ API مباشرة بنجاح!", "success")
    except Exception as e:
        flash(f"حدث خطأ أثناء حذف الصديق من API: {e}", "danger")
    return redirect(url_for("index"))

@app.route("/delete_friend/<string:uid>")
def delete_friend(uid):
    global friends
    friends = [f for f in friends if f['uid'] != uid]
    flash(f"تم حذف UID {uid} محليًا بنجاح!", "danger")
    return redirect(url_for("index"))

@app.route("/remove_friend/<string:uid>")
def remove_friend(uid):
    api_url = f"https://danger-add-friend.vercel.app/remove_friend?uid=4084054630&password=AB69EBAD9D246EA1FE8DAA453EADB8D7CB297FE711114C749883D74A2F0F5037&friend_uid={uid}"
    try:
        requests.get(api_url, timeout=8)
        flash(f"تم حذف UID {uid} من API بنجاح!", "success")
    except Exception as e:
        flash(f"حدث خطأ أثناء الحذف من API: {e}", "danger")
    return redirect(url_for("index"))

@app.route("/fetch_player", methods=["POST"])
def fetch_player():
    global player_info, player_info_raw_json
    uid = request.form.get("uid")
    region = request.form.get("region", "me")
    player_info = None
    player_info_raw_json = None
    try:
        response = requests.get(f"https://r1-gg.vercel.app/info/{region}/{uid}", timeout=10)
        response.raise_for_status()
        data = response.json()
        # format timestamp if exists
        if 'basicinfo' in data and 'lastloginat' in data['basicinfo']:
            data['basicinfo']['lastloginat_formatted'] = format_timestamp(data['basicinfo']['lastloginat'])
        player_info_raw_json = json.dumps(data, indent=4, ensure_ascii=False)
        player_info = data
        flash(f"تم جلب معلومات UID {uid} بنجاح!", "success")
    except Exception as e:
        flash(f"حدث خطأ أثناء جلب المعلومات: {e}", "danger")
    return redirect(url_for("index"))

@app.route("/fetch_outfit", methods=["POST"])
def fetch_outfit():
    global outfit_info
    uid = request.form.get("uid")
    outfit_info = {
        "outfit1": f"https://outfit-lilac.vercel.app/outfit?uid={uid}&key=𝐇4𝐂𝐊 ᴼˣ⁹⁹",
        "outfit2": f"https://hamza-outfit-a1jr.vercel.app/outfit-image?uid={uid}&key=𝗛𝗔𝗠𝗭𝗔 ᴼˣ⁹⁹"
    }
    flash(f"تم جلب Outfit للـ UID {uid} بنجاح!", "success")
    return redirect(url_for("index"))

@app.route("/ban_check", methods=["POST"])
def ban_check():
    global ban_info
    uid = request.form.get("uid")
    ban_info = None
    try:
        response = requests.get(f"https://foubia-ban-check.vercel.app/bancheck?key=xTzPrO&uid={uid}", timeout=10)
        response.raise_for_status()
        try:
            ban_info = response.json()
            ban_info = json.dumps(ban_info, indent=4, ensure_ascii=False)
        except:
            ban_info = response.text
        flash(f"تم فحص UID {uid} بنجاح!", "success")
    except Exception as e:
        flash(f"حدث خطأ أثناء فحص الباند: {e}", "danger")
    return redirect(url_for("index"))

@app.route("/ghost", methods=["POST"])
def ghost():
    global ghost_info
    code = request.form.get("code")
    msg = request.form.get("msg")
    ghost_info = None
    try:
        # Use url_for_ghost to ensure proper encoding of msg
        url = f"https://f9a593a4a34d.ngrok-free.app/ghost?code={code}&name={requests.utils.quote(msg)}&api_key=tmk"
        r = requests.get(url, timeout=10)
        ghost_info = r.text
        flash("تم تشغيل Ghost!", "success")
    except Exception as e:
        ghost_info = f"خطأ: {e}"
        flash("فشل تشغيل Ghost", "danger")
    return redirect(url_for("index"))

@app.route("/clear_player", methods=["POST"])
def clear_player():
    global player_info, player_info_raw_json, ban_info, outfit_info, ghost_info
    player_info = None
    player_info_raw_json = None
    ban_info = None
    outfit_info = None
    ghost_info = None
    flash("تم إلغاء عرض المعلومات", "danger")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
    