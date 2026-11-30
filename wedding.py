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
    .eyebrow{font-family:"Noto Naskh Arabic",serif;font-size:12px;font-weight:600;letter-spacing:1px;color:#c5a36d;margin-bottom:24px}
    .poem{font-family:"Noto Nastaliq Urdu",Gulzar,serif;font-size:clamp(21px,5.6vw,29px);font-weight:400;line-height:3.05;color:#ead8b8;margin:0 auto 22px;text-shadow:0 0 18px rgba(201,167,107,.12)}
    .poem span{display:block}
    .names{font-family:"Noto Nastaliq Urdu",Gulzar,serif;font-size:clamp(48px,12vw,70px);font-weight:400;line-height:2.25;color:#f4dfb6;margin:4px 0;text-shadow:0 0 24px rgba(201,167,107,.2)}
    .names span{font-size:.48em;color:#b99155;padding:0 7px}
    .wish{font-family:"Markazi Text","Noto Naskh Arabic",serif;font-size:22px;font-weight:500;line-height:2.05;color:#e3d2b1;margin:8px 0 20px}
    .rule{width:65px;height:1px;background:#80643b;margin:17px auto}
    .details{font-family:"Markazi Text","Noto Naskh Arabic",serif;font-size:21px;font-weight:600;line-height:2;color:#ead9b9;margin:5px 0}
    .venue{font-family:"Markazi Text","Noto Naskh Arabic",serif;font-size:25px;font-weight:700;color:#f0d9a7;margin:12px 0 5px}
    .address{font-family:"Markazi Text","Noto Naskh Arabic",serif;font-size:19px;font-weight:500;line-height:2;color:#cbbd9f;margin:0 auto;max-width:470px}
    .map{display:inline-block;margin-top:17px;color:#d8b77c;text-decoration:none;font-family:"Markazi Text","Noto Naskh Arabic",serif;font-size:19px;font-weight:600;border-bottom:1px solid #80643b;padding-bottom:4px}
    .closing{font-family:"Noto Nastaliq Urdu",Gulzar,serif;font-size:22px;line-height:2.8;color:#e8d4af;margin:20px 0 0}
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
      <div class="eyebrow step s1">بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ</div>
      <p class="poem">
        <span class="step s2">چه خوش‌تر از بهاری که به عشق آراسته باشد</span>
        <span class="step s3">دو دل هم‌خانه گردند و جهان دلخواسته باشد</span>
        <span class="step s4">امشب آغاز قصه‌ای‌ست از مهر و روشنایی</span>
        <span class="step s5">که با دعای خوبان، تا همیشه پابرجا باشد</span>
      </p>
      <div class="rule step s6"></div>
      <h1 class="names step s7">{{ groom }} <span>و</span> {{ bride }}</h1>
      <p class="wish step s8">با شوق و مهر، شما را به جشن پیوند و آغاز زندگی مشترکمان فرامی‌خوانیم؛<br>بودنتان شادی این شب را کامل‌تر می‌کند.</p>
      <div class="rule step s9"></div>
      <p class="details step s10">{{ wedding_date }} <span> | </span> ساعت {{ wedding_time }}</p>
      <div class="venue step s11">تالار پذیرایی فریال</div>
      <p class="address step s12">{{ address }}</p>
      <a class="map step s13" href="{{ map_url }}" target="_blank" rel="noopener noreferrer">مشاهده مسیر تالار</a>
      <p class="closing step s14">به امید دیدار شما در زیباترین شب زندگی‌مان.</p>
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
