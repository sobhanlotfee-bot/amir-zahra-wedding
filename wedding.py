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
app.secret_key = os.environ.get("SECRET_KEY", "replace-this-secret-key")
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
GUESTS_FILE = BASE_DIR / "guests.csv"
logging.basicConfig(level=logging.INFO)

GROOM = "امیر"
BRIDE = "زهرا"
WEDDING_DATE = "چهارشنبه ۲ دی ۱۴۰۵"
WEDDING_TIME = "۱۹:۰۰ تا ۲۲:۰۰"
ADDRESS = "سمنان، میدان معلم، بلوار بسیج، جنب ورزشگاه الغدیر، تالار پذیرایی فریال"
MAP_URL = "https://www.google.com/maps/dir/?api=1&destination=35.5868900%2C53.3861140&travelmode=driving&dir_action=navigate"
COUNTDOWN_DATE = "2026-12-23T19:00:00+03:30"
PHOTO_NAMES = ["wedding-photo.jpg", "photo1.jpg", "photo2.jpg", "photo3.jpg", "photo4.jpg", "photo5.jpg", "photo6.jpg"]
MUSIC_EXISTS = (STATIC_DIR / "music.mp3").is_file()
VIDEO_EXISTS = (STATIC_DIR / "wedding.mp4").is_file()

def existing_static_files(names):
    return ["/static/" + quote(name) for name in names if (STATIC_DIR / name).is_file()]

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
        app.logger.exception("Telegram notification failed")
        return False

def save_guest(name, count, attendance):
    exists = GUESTS_FILE.exists()
    with GUESTS_FILE.open("a", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        if not exists:
            writer.writerow(["تاریخ ثبت", "نام مهمان", "تعداد نفرات", "وضعیت حضور"])
        writer.writerow([datetime.now().isoformat(timespec="seconds"), name, count, attendance])

PAGE = r"""
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="theme-color" content="#090909">
  <meta name="description" content="دعوت‌نامه جشن پیوند امیر و زهرا">
  <title>دعوت‌نامه امیر و زهرا</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Markazi+Text:wght@400;500;600;700&family=Noto+Naskh+Arabic:wght@400;500;600;700&family=Noto+Nastaliq+Urdu:wght@400;700&family=Vazirmatn:wght@300;400;500;600&display=swap" rel="stylesheet">
  <style>
    *{box-sizing:border-box}
    html,body{margin:0;min-height:100%;background:#090909;color:#f0d9a7}
    body{font-family:"Markazi Text","Noto Naskh Arabic",serif;font-weight:500;letter-spacing:0}
    .intro{position:fixed;inset:0;z-index:10;background:#000;display:flex;align-items:center;justify-content:center;padding:16px}
    .intro video{display:block;width:100%;height:100%;object-fit:contain}
    .skip-intro{position:absolute;bottom:max(24px,env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);border:1px solid #9a7a49;border-radius:30px;background:rgba(0,0,0,.68);color:#f0d9a7;padding:10px 24px;font:600 17px "Markazi Text",serif;cursor:pointer}
    .invitation{display:none;min-height:100svh;width:100%;align-items:flex-start;justify-content:center;padding:105px 22px 38px;background:#090909;text-align:center}
    .invitation.show{display:flex}
    .content{width:min(100%,560px);margin:auto}
    .eyebrow{font-family:"Noto Nastaliq Urdu","Noto Naskh Arabic",serif;font-size:clamp(19px,4.8vw,23px);font-weight:400;letter-spacing:0;color:#e6c98e;margin:0 0 24px;text-shadow:0 2px 14px rgba(201,167,107,.18)}
    .poem{font-family:"Noto Nastaliq Urdu","Noto Naskh Arabic",serif;font-size:clamp(24px,6vw,32px);font-weight:400;line-height:2.65;color:#f0dfc0;margin:0 auto 20px;text-shadow:0 2px 18px rgba(201,167,107,.18)}
    .poem span{display:block}
    .names{font-family:"Noto Nastaliq Urdu","Noto Naskh Arabic",serif;font-size:clamp(56px,14vw,82px);font-weight:400;line-height:2.05;background:linear-gradient(115deg,#f8e8bd 8%,#c99d50 48%,#fff0c9 88%);-webkit-background-clip:text;background-clip:text;color:transparent;margin:0 0 10px;text-shadow:0 8px 22px rgba(201,157,80,.12)}
    .names span{font-size:.42em;color:#c99d50;-webkit-text-fill-color:#c99d50;padding:0 8px}
    .wish{font-family:"Markazi Text","Noto Naskh Arabic",serif;font-size:clamp(23px,5.8vw,27px);font-weight:600;line-height:1.9;color:#f0e2c7;margin:10px 0 18px}
    .rule{width:88px;height:1px;background:linear-gradient(90deg,transparent,#c99d50,transparent);margin:18px auto}
    .details{font-family:"Markazi Text","Noto Naskh Arabic",serif;font-size:clamp(23px,5.7vw,27px);font-weight:700;line-height:1.9;color:#e8c98d;margin:8px 0}
    .venue{font-family:"Markazi Text","Noto Naskh Arabic",serif;font-size:27px;font-weight:700;color:#f3dba9;margin:12px 0 5px}
    .address{font-family:"Markazi Text","Noto Naskh Arabic",serif;font-size:20px;font-weight:500;line-height:2;color:#d9c9aa;margin:0 auto;max-width:470px}
    .map{display:inline-block;margin-top:17px;color:#e6c98e;text-decoration:none;font-family:"Markazi Text","Noto Naskh Arabic",serif;font-size:20px;font-weight:700;border-bottom:1px solid #b68b49;padding-bottom:5px}
    .closing{font-family:"Noto Nastaliq Urdu","Noto Naskh Arabic",serif;font-size:clamp(21px,5.4vw,25px);line-height:2.55;color:#ead7b4;margin:20px 0 0;text-shadow:0 2px 15px rgba(201,167,107,.14)}
    .content{padding:18px 0 28px}
    @media(max-width:420px){.invitation{padding-left:18px;padding-right:18px}.names{font-size:clamp(52px,13.5vw,68px)}.poem{font-size:clamp(23px,6vw,27px)}}
    .step{opacity:0;transform:translateY(-10px);animation:appear-down 2s cubic-bezier(.22,.61,.36,1) forwards;will-change:opacity,transform}
    .s1{animation-delay:.7s}.s2{animation-delay:3.2s}.s3{animation-delay:5.7s}
    .s4{animation-delay:8.2s}.s5{animation-delay:10.7s}.s6{animation-delay:13.2s}
    .s7{animation-delay:15.7s}.s8{animation-delay:18.2s}.s9{animation-delay:20.7s}
    .s10{animation-delay:23.2s}.s11{animation-delay:25.7s}.s12{animation-delay:28.2s}
    .s13{animation-delay:30.7s}.s14{animation-delay:33.2s}
    @keyframes appear-down{to{opacity:1;transform:translateY(0)}}
    @media(prefers-reduced-motion:reduce){.step{opacity:1;transform:none;animation:none}}
    @media(max-height:760px){.invitation{align-items:flex-start;padding-top:72px;padding-bottom:24px}.poem{margin-bottom:10px}.rule{margin:12px auto}.closing{margin-top:12px}}
  </style>
</head>
<body>
  <section class="intro" id="intro">
    <video id="introVideo" autoplay muted playsinline controls preload="auto">
      <source src="/static/intro.mp4" type="video/mp4">
      مرورگر شما از پخش ویدئو پشتیبانی نمی‌کند.
    </video>
    <button class="skip-intro" id="skipIntro" type="button">ورود به دعوت‌نامه</button>
  </section>
  <main class="invitation" id="invitation">
    <article class="content">
      <div class="eyebrow step s1">به نامش و در پناهش</div>
      <p class="poem">
        <span class="step s2">خوشا به بخت بلندم که در کنار منی</span>
      </p>
      <div class="rule step s6"></div>
      <h1 class="names step s3">{{ bride }} <span>و</span> {{ groom }}</h1>
      <p class="wish step s4">میزبان شما هستیم در تالار فریال</p>
      <div class="rule step s9"></div>
      <p class="details step s5">چهارشنبه ۲ دی ماه</p>
      <p class="wish step s6">حضور ارزشمند شما مایه ی افتخار و زیبایی این جشن خواهد بود.</p>
      <p class="closing step s7">چنانچه افتخار میزبانی شما را نداریم ، لطفابه ما اطلاع دهید.</p>
      <a class="map step s8" href="{{ map_url }}" target="_blank" rel="noopener noreferrer">مشاهده مسیر تالار</a>
    </article>
  </main>
  <script>
    (function () {
      const intro = document.getElementById("intro");
      const video = document.getElementById("introVideo");
      const invitation = document.getElementById("invitation");
      const skip = document.getElementById("skipIntro");
      let opened = false;

      function openInvitation() {
        if (opened) return;
        opened = true;
        try { video.pause(); } catch (e) {}
        intro.remove();
        invitation.classList.add("show");
        window.scrollTo(0, 0);
      }

      video.addEventListener("ended", openInvitation);
      video.addEventListener("error", openInvitation);
      skip.addEventListener("click", openInvitation);
      const playAttempt = video.play();
      if (playAttempt && typeof playAttempt.catch === "function") {
        playAttempt.catch(function () {
          skip.textContent = "برای تماشای فیلم پخش را بزنید؛ یا ورود به دعوت‌نامه";
        });
      }
    })();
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
        elif count not in allowed_counts or attendance not in allowed_attendance:
            message = "لطفاً گزینه‌های فرم را بررسی کنید."
        else:
            try:
                save_guest(name, count, attendance)
                send_telegram_message(
                    "💌 پاسخ جدید دعوت‌نامه عروسی\n\n"
                    f"نام: {html.escape(name)}\nتعداد نفرات: {count}\nوضعیت: {attendance}"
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
