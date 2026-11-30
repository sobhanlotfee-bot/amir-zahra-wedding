import os
import csv
import html
import logging
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from flask import Flask, request, render_template_string
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
GUESTS_FILE = BASE_DIR / "guests.csv"
logging.basicConfig(level=logging.INFO)

BRIDE = "زهرا"
GROOM = "امیر"
WEDDING_DATE = "چهارشنبه ۲ دی ۱۴۰۵"
WEDDING_TIME = "۱۹:۰۰ تا ۲۲:۰۰"
ADDRESS = "سمنان، میدان معلم، بلوار بسیج، جنب ورزشگاه الغدیر، تالار پذیرایی فریال"
MAP_URL = (
    "https://www.google.com/maps/dir/?api=1"
    "&destination=35.5868900%2C53.3861140"
    "&travelmode=driving&dir_action=navigate"
)
COUNTDOWN_DATE = "2026-12-23T19:00:00+03:30"

PHOTO_NAMES = ["wedding-photo.jpg", "photo1.jpg", "photo2.jpg", "photo3.jpg",
               "photo4.jpg", "photo5.jpg", "photo6.jpg"]
MUSIC_EXISTS = (STATIC_DIR / "music.mp3").is_file()
VIDEO_EXISTS = (STATIC_DIR / "wedding.mp4").is_file()

def existing_static_files(names):
    return ["/static/" + quote(name) for name in names
            if (STATIC_DIR / name).is_file()]

def send_telegram_message(message):
    token = os.environ.get("BOT_TOKEN")
    chat_id = os.environ.get("ADMIN_CHAT_ID")
    if not token or not chat_id:
        app.logger.info("Telegram credentials are not configured.")
        return False
    try:
        import json
        import urllib.request
        data = json.dumps({"chat_id": chat_id, "text": message}).encode("utf-8")
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{token}/sendMessage",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            return response.status == 200
    except Exception:
        app.logger.exception("Telegram message failed")
        return False

def save_guest(name, count, attendance):
    exists = GUESTS_FILE.exists()
    with GUESTS_FILE.open("a", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        if not exists:
            writer.writerow(["تاریخ ثبت", "نام مهمان", "تعداد نفرات", "وضعیت حضور"])
        writer.writerow([datetime.now().isoformat(timespec="seconds"),
                         name, count, attendance])

PAGE = r"""
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#123c3b">
<meta name="description" content="دعوت‌نامه عروسی امیر و زهرا">
<title>دعوت‌نامه عروسی امیر و زهرا</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700&family=Amiri:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/static/cinematic.css">
<style>
@font-face {
  font-family: "IranNastaliq";
  src: url("/static/fonts/IranNastaliq.ttf") format("truetype");
  font-display: swap;
}
:root {
  --teal:#123f3d; --deep:#092a2b; --jade:#286b63;
  --gold:#bd9658; --pale:#f3e5c9; --paper:#fff9ed;
  --ink:#33413b; --muted:#77766a;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:radial-gradient(ellipse at 50% 20%,#2d6960,#092a2b 75%);color:var(--ink);font-family:Vazirmatn,Tahoma,sans-serif;min-height:100vh}
button,input,select{font:inherit}
button,a{-webkit-tap-highlight-color:transparent}
.nastaliq{font-family:IranNastaliq,Amiri,serif;font-weight:normal}
#cover{
 position:fixed;inset:0;z-index:20;display:grid;place-items:center;
 padding:22px;background:
 radial-gradient(ellipse at 50% 35%,rgba(229,199,139,.15),transparent 45%),
 linear-gradient(145deg,#1d5953,#092a2b 72%);
 transition:opacity .9s ease,visibility .9s ease;
}
#cover::before{content:"";position:absolute;inset:12px;border:1px solid rgba(220,190,130,.65);border-radius:24px;pointer-events:none}
#cover::after{content:"";position:absolute;inset:20px;border:1px solid rgba(220,190,130,.22);border-radius:18px;pointer-events:none}
.cover-card{
 position:relative;width:min(100%,430px);min-height:min(690px,84dvh);
 display:flex;flex-direction:column;align-items:center;justify-content:center;
 padding:48px 25px;text-align:center;border-radius:8px;
 color:var(--pale);border:1px solid rgba(221,190,132,.8);
 outline:1px solid rgba(221,190,132,.35);outline-offset:7px;
 background:
  linear-gradient(135deg,rgba(255,255,255,.07),transparent 35%),
  radial-gradient(ellipse at 50% 10%,#28665e,#123f3d 58%,#0b302f);
 box-shadow:0 28px 80px rgba(0,0,0,.4),inset 0 0 50px rgba(0,0,0,.15);
 transform:translateY(12px);animation:floatIn 1.1s ease forwards;
}
.cover-card:before,.cover-card:after{content:"✧";position:absolute;color:#d9bd83;font-size:28px}
.cover-card:before{top:22px;right:25px}.cover-card:after{bottom:22px;left:25px}
.cover-kicker{font-size:12px;letter-spacing:3px;color:#e3c991}
.cover-title{font-size:clamp(35px,10vw,53px);line-height:1.9;margin:18px 0 5px;color:#fff4dc}
.cover-names{font-family:IranNastaliq,Amiri,serif;font-size:clamp(43px,12vw,65px);line-height:1.8;color:#e9d3a6}
.cover-date{margin-top:16px;font-size:14px;line-height:2.2;color:#f1e4c9}
.cover-rule{width:125px;height:1px;background:linear-gradient(90deg,transparent,#d8b979,transparent);margin:22px auto}
.open-card{
 margin-top:28px;border:1px solid #d6b879;border-radius:50px;
 padding:13px 28px;background:linear-gradient(135deg,#e8d2a4,#b88d4c);
 color:#173d39;font-weight:700;box-shadow:0 8px 25px #061e1e66;
 transition:transform .25s,box-shadow .25s;
}
.open-card:active{transform:scale(.96)}
.cover-note{font-size:11px;color:#d8c49c;margin-top:13px}
#cover.open{opacity:0;visibility:hidden;pointer-events:none}
#invitation{width:min(100% - 24px,760px);margin:25px auto 50px;opacity:0;transform:translateY(28px);transition:opacity 1s,transform 1s}
#invitation.show{opacity:1;transform:none}
.sheet{
 position:relative;overflow:hidden;padding:clamp(25px,6vw,58px) clamp(18px,6vw,58px);
 border-radius:12px;background:
  radial-gradient(ellipse at 10% 10%,rgba(255,255,255,.9),transparent 40%),
  repeating-linear-gradient(0deg,rgba(153,125,81,.025) 0px,rgba(153,125,81,.025) 1px,transparent 1px,transparent 5px),
  var(--paper);
 box-shadow:0 24px 70px rgba(0,0,0,.32);
}
.sheet:before{content:"";position:absolute;inset:11px;border:1px solid #c6a66c;border-radius:7px;pointer-events:none}
.sheet:after{content:"";position:absolute;inset:17px;border:1px solid rgba(198,166,108,.35);border-radius:4px;pointer-events:none}
.inner{position:relative;z-index:1;text-align:center}
.eyebrow{font-size:11px;letter-spacing:3px;color:#9d7b45}
.flourish{color:#b48d50;font-size:24px;letter-spacing:8px;margin:17px 0}
.poem{font-family:Amiri,serif;font-size:clamp(18px,4vw,23px);line-height:2.15;color:#5a6258;margin:16px auto 20px;max-width:560px}
.names{font-family:IranNastaliq,Amiri,serif;font-size:clamp(48px,12vw,76px);line-height:1.8;color:#174b46;margin:8px 0}
.amp{font-family:Amiri,serif;color:#b38a4c;font-size:25px;margin:0 10px}
.invite-line{font-size:14px;line-height:2.4;color:#686e62;max-width:520px;margin:8px auto}
.details{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:28px auto;max-width:510px}
.detail{padding:17px 10px;border:1px solid #d7c49f;border-radius:12px;background:#fffdf7}
.detail small{display:block;color:#9a8057;font-size:11px;margin-bottom:7px}
.detail strong{font-size:15px;color:#254d46}
.address{padding:20px 14px;border:1px solid #d7c49f;border-radius:13px;background:#fbf4e6;line-height:2.2;font-size:14px}
.map-button,.submit{
 display:inline-flex;align-items:center;justify-content:center;gap:8px;
 border:0;border-radius:40px;padding:13px 24px;text-decoration:none;
 color:#fff8e9;background:linear-gradient(135deg,#28665e,#103c39);
 box-shadow:0 8px 18px rgba(18,63,61,.16);font-weight:600;margin-top:15px;
}
.section-heading{font-family:IranNastaliq,Amiri,serif;font-size:clamp(30px,7vw,42px);color:#174b46;margin:24px 0 8px}
.music-control{
 position:fixed;z-index:10;bottom:18px;left:18px;width:54px;height:54px;
 border-radius:50%;border:1px solid #d9bd83;color:#f8e9c9;
 background:#123f3d;box-shadow:0 8px 25px #0004;font-size:20px;
}
.music-caption{position:fixed;z-index:10;bottom:78px;left:14px;background:#123f3d;color:#f8e9c9;padding:7px 12px;border-radius:30px;font-size:10px}
.countdown{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin:20px 0}
.unit{min-width:76px;padding:12px 8px;border:1px solid #d7c49f;border-radius:11px;background:#fffdf7}
.unit b{display:block;font-family:Georgia,serif;font-size:25px;color:#174b46}
.unit span{font-size:11px;color:#8b806d}
.rsvp{margin-top:28px;padding-top:20px;border-top:1px solid #ddcfb3}
.form-row{text-align:right;margin:13px 0}
.form-row label{display:block;font-size:13px;color:#58665d;margin-bottom:7px}
.field{width:100%;padding:13px;border:1px solid #d5c6a8;border-radius:10px;background:#fffdf8;color:#33413b;outline:none}
.field:focus{border-color:#9c7a46;box-shadow:0 0 0 3px #bd965822}
.submit{width:100%;cursor:pointer}
.flash{padding:13px;border-radius:10px;background:#e8f1e8;color:#24513f;font-size:13px;margin:14px 0}
.gallery{display:grid;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:12px;margin-top:18px}
.gallery img{width:100%;height:170px;object-fit:cover;border-radius:12px;border:1px solid #d4bd91}
.footer{margin:26px 0 8px;color:#7b745f;font-size:13px;line-height:2}
@keyframes floatIn{to{transform:none}}
@media(max-width:480px){#invitation{width:calc(100% - 18px);margin:13px auto 35px}.sheet{padding:31px 18px}.details{gap:8px}.detail{padding:14px 6px}.cover-card{min-height:78dvh}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
</style>
</head>
<body>
<section id="cover" aria-label="روی کارت دعوت">
 <div class="cover-card">
  <div class="cover-kicker">YOU ARE CORDIALLY INVITED</div>
  <div class="cover-title nastaliq">دعوت‌نامه</div>
  <div class="cover-rule"></div>
  <div class="cover-names">{{ groom }} <span class="amp">و</span> {{ bride }}</div>
  <div class="cover-date">{{ wedding_date }}<br>ساعت {{ wedding_time }}</div>
  <button class="open-card" id="open-card" type="button">گشودن کارت ✦</button>
  <div class="cover-note">برای دیدن دعوت‌نامه، روی کارت بزنید</div>
 </div>
</section>

<main id="invitation">
 <article class="sheet">
  <div class="inner">
   <div class="eyebrow">به نام عشق، به نام آغاز</div>
   <div class="flourish">✧ ❦ ✧</div>
   <p class="poem">
    به شوقِ لحظه‌ای که عشق، شکوفه می‌کند<br>
    و در کنار عزیزان، زندگی ترانه می‌شود<br>
    حضور سبزتان، روشنیِ جشن ماست<br>
    قدم‌تان بر چشم؛ دل‌مان به دیدارتان خوش است
   </p>
   <div class="flourish">❦</div>
   <div class="invite-line">با مهر و شادی، شما را به جشن پیوند و آغاز زندگی‌مان دعوت می‌کنیم</div>
   <h1 class="names">{{ groom }} <span class="amp">و</span> {{ bride }}</h1>
   <div class="flourish">✧ ✧ ✧</div>
   <div class="details">
    <div class="detail"><small>روز برگزاری</small><strong>{{ wedding_date }}</strong></div>
    <div class="detail"><small>زمان جشن</small><strong>{{ wedding_time }}</strong></div>
   </div>
   <h2 class="section-heading">نشانی جشن</h2>
   <div class="address">⌖<br>{{ address }}</div>
   <a class="map-button" href="{{ map_url }}" target="_blank" rel="noopener">مشاهده مسیر روی نقشه ↗</a>

   {% if photos %}
   <h2 class="section-heading">قاب‌هایی از خاطره</h2>
   <div class="gallery">
    {% for photo in photos %}<img src="{{ photo }}" alt="عکس یادگاری" loading="lazy">{% endfor %}
   </div>
   {% endif %}

   {% if video_exists %}
   <h2 class="section-heading">لحظه‌های ما</h2>
   <video controls playsinline preload="metadata" style="width:100%;border-radius:12px">
    <source src="/static/wedding.mp4" type="video/mp4">
   </video>
   {% endif %}

   <div class="rsvp">
    <h2 class="section-heading">پاسخ به دعوت</h2>
    <p class="invite-line">لطفاً ما را از افتخار حضورتان آگاه کنید.</p>
    {% if message %}<div class="flash">{{ message }}</div>{% endif %}
    <form method="POST" action="/">
     <div class="form-row"><label for="guest-name">نام و نام خانوادگی</label><input class="field" id="guest-name" name="name" maxlength="80" required placeholder="نام شما"></div>
     <div class="form-row"><label for="guest-count">تعداد نفرات</label><select class="field" id="guest-count" name="count" required>
      <option value="1">۱ نفر</option><option value="2">۲ نفر</option><option value="3">۳ نفر</option><option value="4">۴ نفر</option><option value="5">۵ نفر</option><option value="6">۶ نفر</option>
     </select></div>
     <div class="form-row"><label for="attendance">وضعیت حضور</label><select class="field" id="attendance" name="attendance" required>
      <option value="حضور دارم">با افتخار می‌آیم</option><option value="متأسفانه نمی‌توانم بیایم">متأسفانه امکان حضور ندارم</option>
     </select></div>
     <button class="submit" type="submit">ثبت پاسخ ✦</button>
    </form>
   </div>
   <div class="flourish">❦ ✧ ❦</div>
   <div class="names" style="font-size:clamp(34px,8vw,48px)">چشم‌انتظار دیدار شماییم</div>
   <div class="footer">با مهر، {{ groom }} و {{ bride }}</div>
  </div>
 </article>
</main>

{% if music_exists %}
<audio id="wedding-music" src="/static/music.mp3" loop preload="auto"></audio>
<button class="music-control" id="music-control" type="button" aria-label="پخش یا توقف موسیقی">♫</button>
<div class="music-caption" id="music-caption">موسیقی مراسم · برای پخش لمس کنید</div>
{% endif %}

<script src="/static/cinematic.js" defer></script>
<script>
const cover = document.getElementById("cover");
const invitation = document.getElementById("invitation");
const openButton = document.getElementById("open-card");
const music = document.getElementById("wedding-music");
const musicButton = document.getElementById("music-control");
const musicCaption = document.getElementById("music-caption");
let opened = false;

async function startMusic() {
  if (!music) return;
  try {
    music.volume = 0.48;
    await music.play();
    if (musicButton) musicButton.textContent = "♫";
    if (musicCaption) musicCaption.textContent = "موسیقی در حال پخش است";
  } catch (error) {
    if (musicCaption) musicCaption.textContent = "برای پخش موسیقی، دکمه ♫ را لمس کنید";
  }
}
openButton.addEventListener("click", async () => {
  if (opened) return;
  opened = true;
  cover.classList.add("open");
  invitation.classList.add("show");
  document.body.style.overflow = "auto";
  await startMusic();
  setTimeout(() => cover.remove(), 1000);
});
if (musicButton) {
  musicButton.addEventListener("click", async () => {
    if (music.paused) await startMusic();
    else {
      music.pause();
      musicButton.textContent = "▶";
      if (musicCaption) musicCaption.textContent = "موسیقی متوقف شد";
    }
  });
}
const target = new Date({{ countdown_date | tojson }}).getTime();
function tick() {
  const d = Math.max(0, target - Date.now());
  const vals = [
    Math.floor(d / 86400000),
    Math.floor((d % 86400000) / 3600000),
    Math.floor((d % 3600000) / 60000),
    Math.floor((d % 60000) / 1000)
  ];
  const box = document.getElementById("countdown");
  if (box) box.innerHTML = vals.map((v,i) =>
    '<div class="unit"><b>' + String(v).padStart(2,"0") +
    '</b><span>' + ["روز","ساعت","دقیقه","ثانیه"][i] + '</span></div>'
  ).join("");
}
tick();
setInterval(tick,1000);
</script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    message = ""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        count = request.form.get("count", "1").strip()
        attendance = request.form.get("attendance", "").strip()
        allowed_counts = {"1", "2", "3", "4", "5", "6"}
        allowed_attendance = {"حضور دارم", "متأسفانه نمی‌توانم بیایم"}
        if not name or len(name) > 80:
            message = "لطفاً نام خود را به‌درستی وارد کنید."
        elif count not in allowed_counts:
            message = "تعداد نفرات انتخاب‌شده معتبر نیست."
        elif attendance not in allowed_attendance:
            message = "لطفاً وضعیت حضور را انتخاب کنید."
        else:
            try:
                save_guest(name, count, attendance)
                safe_name = html.escape(name)
                send_telegram_message(
                    "💌 پاسخ جدید دعوت‌نامه عروسی\n\n"
                    f"نام: {safe_name}\nتعداد نفرات: {count}\nوضعیت: {attendance}"
                )
                message = "پاسخ شما با موفقیت ثبت شد. از همراهی شما سپاسگزاریم."
            except Exception:
                app.logger.exception("Could not save RSVP")
                message = "ثبت پاسخ با مشکل روبه‌رو شد. لطفاً دوباره تلاش کنید."

    return render_template_string(
        PAGE,
        groom=GROOM,
        bride=BRIDE,
        wedding_date=WEDDING_DATE,
        wedding_time=WEDDING_TIME,
        address=ADDRESS,
        map_url=MAP_URL,
        countdown_date=COUNTDOWN_DATE,
        photos=existing_static_files(PHOTO_NAMES),
        video_exists=VIDEO_EXISTS,
        music_exists=MUSIC_EXISTS,
        message=message,
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
