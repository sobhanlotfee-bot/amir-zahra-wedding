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
    body{font-family:"Markazi Text","Noto Naskh Arabic",serif;font-weight:500;letter-spacing:0;background-image:linear-gradient(rgba(0,0,0,.43),rgba(0,0,0,.56)),url("/static/background.png");background-position:center center;background-size:cover;background-repeat:no-repeat;background-attachment:fixed}
    .invitation{position:relative;z-index:1;display:flex;min-height:100svh;width:100%;align-items:flex-start;justify-content:center;padding:105px 22px 38px;background:transparent;text-align:center}
    .content{width:min(100%,560px);margin:auto}
    .eyebrow{font-family:"Noto Nastaliq Urdu",serif;font-size:clamp(16px,4.1vw,19px);font-weight:400;letter-spacing:0;color:#e6c98e;margin:0 0 17px;text-shadow:0 2px 14px rgba(201,167,107,.18)}
    .poem{font-family:"Noto Nastaliq Urdu",serif;font-size:clamp(19px,4.8vw,23px);font-weight:400;line-height:2.35;color:#f0dfc0;margin:0 auto 12px;text-shadow:0 2px 18px rgba(201,167,107,.18)}
    .poem span{display:block}
    .names{font-family:"Noto Nastaliq Urdu",serif;font-size:clamp(43px,10.5vw,61px);font-weight:400;line-height:1.9;background:linear-gradient(115deg,#f8e8bd 8%,#c99d50 48%,#fff0c9 88%);-webkit-background-clip:text;background-clip:text;color:transparent;margin:0 0 7px;text-shadow:0 8px 22px rgba(201,157,80,.12)}
    .names span{font-size:.42em;color:#c99d50;-webkit-text-fill-color:#c99d50;padding:0 7px}
    .wish{font-family:"Noto Nastaliq Urdu",serif;font-size:clamp(17px,4.2vw,20px);font-weight:400;line-height:2.25;color:#f0e2c7;margin:7px 0 12px}
    .rule{width:76px;height:1px;background:linear-gradient(90deg,transparent,#c99d50,transparent);margin:13px auto}
    .details{font-family:"Noto Nastaliq Urdu",serif;font-size:clamp(18px,4.4vw,21px);font-weight:400;line-height:2.15;color:#e8c98d;margin:6px 0}
    .venue{font-family:"Noto Nastaliq Urdu",serif;font-size:21px;font-weight:400;color:#f3dba9;margin:9px 0 4px}
    .address{font-family:"Noto Nastaliq Urdu",serif;font-size:17px;font-weight:400;line-height:2.2;color:#d9c9aa;margin:0 auto;max-width:470px}
    .map{display:inline-block;margin-top:12px;color:#e6c98e;text-decoration:none;font-family:"Noto Nastaliq Urdu",serif;font-size:17px;font-weight:400;border-bottom:1px solid #b68b49;padding-bottom:4px}
    .closing{font-family:"Noto Nastaliq Urdu",serif;font-size:clamp(17px,4.2vw,20px);line-height:2.35;color:#ead7b4;margin:13px 0 0;text-shadow:0 2px 15px rgba(201,167,107,.14)}
    .content{padding:12px 0 22px}
    .invitation{padding-top:62px;padding-bottom:25px}
    @media(max-width:420px){body{background-attachment:scroll}.invitation{padding-left:18px;padding-right:18px}.names{font-size:clamp(40px,10.5vw,52px)}.poem{font-size:clamp(18px,4.8vw,21px)}.wish,.closing{font-size:17px}}
    .step{opacity:0;transform:translateY(-10px);animation:appear-down 2s cubic-bezier(.22,.61,.36,1) forwards;animation-play-state:paused;will-change:opacity,transform}
    .invitation.is-live .step{animation-play-state:running}
    .s1{animation-delay:.7s}.s2{animation-delay:3.2s}.s3{animation-delay:5.7s}
    .s4{animation-delay:8.2s}.s5{animation-delay:10.7s}.s6{animation-delay:13.2s}
    .s7{animation-delay:15.7s}.s8{animation-delay:18.2s}.s9{animation-delay:20.7s}
    .s10{animation-delay:23.2s}.s11{animation-delay:25.7s}.s12{animation-delay:28.2s}
    .s13{animation-delay:30.7s}.s14{animation-delay:33.2s}
    @keyframes appear-down{to{opacity:1;transform:translateY(0)}}
    @media(prefers-reduced-motion:reduce){.step{opacity:0;transform:translateY(-10px);animation:none}.invitation.is-live .step{opacity:1;transform:none}}
    @media(max-height:760px){.invitation{align-items:flex-start;padding-top:72px;padding-bottom:24px}.poem{margin-bottom:10px}.rule{margin:12px auto}.closing{margin-top:12px}}
  
    /* Editorial cream-paper invitation intro */
    .letter-intro{position:fixed;inset:0;z-index:1000;display:grid;place-items:center;overflow:hidden;padding:30px 20px;background:radial-gradient(ellipse at 50% 38%,rgba(255,255,252,.98) 0%,rgba(248,244,235,.98) 48%,#e9dfcf 100%);color:#6e604e;text-align:center;transition:opacity .9s ease,visibility .9s ease}
    .letter-intro::before{content:"";position:absolute;inset:14px;border:1px solid rgba(165,137,94,.42);pointer-events:none}
    .letter-intro::after{content:"";position:absolute;inset:23px;border:1px solid rgba(165,137,94,.16);pointer-events:none;background:radial-gradient(circle at 8% 12%,rgba(174,145,103,.13) 0 1px,transparent 1.7px),radial-gradient(circle at 92% 88%,rgba(174,145,103,.12) 0 1px,transparent 1.7px);background-size:17px 17px}
    .letter-intro.is-hidden{opacity:0;visibility:hidden;pointer-events:none}
    .letter-intro-inner{width:min(100%,460px);display:flex;flex-direction:column;align-items:center;gap:23px;position:relative;z-index:1}
    .letter-ornament{width:116px;height:35px;color:#b39a72;opacity:.85;margin-bottom:-10px}
    .letter-kicker{font-family:"Vazirmatn",sans-serif;font-size:12px;letter-spacing:.5px;color:#927d5e;margin:0}
    .letter-envelope-scene{position:relative;width:min(84vw,370px);height:min(58vw,236px);min-height:190px;perspective:1200px;filter:drop-shadow(0 24px 24px rgba(76,59,37,.19))}
    .letter-envelope{position:absolute;inset:0;transform:rotate(-1.2deg);transform-style:preserve-3d}
    .letter-envelope-back{position:absolute;inset:0;border:1px solid #d4c4a9;border-radius:4px;background:linear-gradient(135deg,#fffdf7 0%,#f4eddf 48%,#e9decb 100%);box-shadow:inset 0 0 0 5px rgba(255,255,255,.28),inset 0 0 28px rgba(153,125,83,.08)}
    .letter-card{position:absolute;z-index:2;left:9%;right:9%;bottom:7px;height:91%;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:8px;background:repeating-linear-gradient(0deg,rgba(174,150,111,.025) 0 1px,transparent 1px 4px),linear-gradient(145deg,#fffefa,#faf6ed);border:1px solid #ded1bc;color:#8a7556;box-shadow:0 7px 22px rgba(80,60,35,.13),inset 0 0 0 5px rgba(255,255,255,.65);transition:transform 1.25s cubic-bezier(.2,.8,.2,1) .12s}
    .letter-card::before{content:"";position:absolute;inset:10px;border:1px solid rgba(177,151,111,.26);pointer-events:none}
    .letter-card small{font-family:"Vazirmatn",sans-serif;font-size:11px;color:#9b896d;letter-spacing:.4px}
    .letter-card strong{font-family:"Noto Naskh Arabic","Markazi Text",serif;font-size:clamp(32px,8.5vw,43px);font-weight:500;line-height:1.55;color:#806b4e}
    .letter-card em{font-size:15px;font-style:normal;color:#a38b67}
    .letter-envelope-pocket{position:absolute;z-index:3;inset:0;background:linear-gradient(145deg,#f6efe3 0%,#e9ddca 100%);clip-path:polygon(0 0,50% 59%,100% 0,100% 100%,0 100%);border:1px solid #d1c0a5}
    .letter-envelope-pocket::after{content:"";position:absolute;inset:0;background:linear-gradient(35deg,rgba(255,255,255,.55),transparent 56%),linear-gradient(145deg,transparent 49.7%,rgba(168,143,105,.16) 50%,transparent 50.4%)}
    .letter-envelope-flap{position:absolute;z-index:5;inset:0;background:linear-gradient(160deg,#fffaf0 0%,#e9decc 100%);clip-path:polygon(0 0,100% 0,50% 66%);transform-origin:50% 0;transition:transform .9s cubic-bezier(.25,.7,.2,1);backface-visibility:visible;filter:drop-shadow(0 3px 3px rgba(90,70,42,.08))}
    .letter-seal{position:absolute;z-index:7;left:50%;top:48%;width:54px;height:54px;display:grid;place-items:center;transform:translate(-50%,-50%);border-radius:50%;border:1px solid #bca47a;background:radial-gradient(circle at 35% 28%,#fffdf5,#e8dcc5 76%);color:#92774e;box-shadow:0 4px 12px rgba(75,57,32,.18),inset 0 0 0 4px rgba(255,255,255,.6);font-family:Georgia,serif;font-size:15px;letter-spacing:1px;transition:opacity .3s,transform .45s}
    .letter-seal::before{content:"";position:absolute;inset:5px;border:1px solid rgba(177,151,111,.55);border-radius:50%}
    .letter-envelope-outline{position:absolute;z-index:6;inset:0;border:1px solid rgba(181,157,120,.65);border-radius:4px;pointer-events:none}
    .letter-intro.is-opening .letter-envelope-flap{transform:rotateX(180deg);z-index:1}
    .letter-intro.is-opening .letter-seal{opacity:0;transform:translate(-50%,-50%) scale(1.45)}
    .letter-intro.is-opening .letter-card{transform:translateY(-79%)}
    .letter-intro.is-opening .letter-envelope{animation:letter-envelope-fade 1.25s ease 1.15s forwards}
    .letter-open-button{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:48px;padding:12px 31px;border:1px solid #bda47a;border-radius:999px;background:linear-gradient(135deg,#fffefa,#f5efe4);color:#786344;font-family:"Vazirmatn",sans-serif;font-size:13px;font-weight:500;cursor:pointer;box-shadow:0 7px 20px rgba(94,74,45,.1),inset 0 0 0 3px rgba(255,255,255,.7);transition:background .25s,transform .25s,box-shadow .25s}
    .letter-open-button:hover{background:#f5eee2;transform:translateY(-2px);box-shadow:0 10px 24px rgba(94,74,45,.14)}
    .letter-open-button:focus-visible{outline:2px solid #a58a60;outline-offset:4px}
    .letter-hint{margin:-8px 0 0;color:#a3947d;font-family:"Vazirmatn",sans-serif;font-size:11px}
    @keyframes letter-envelope-fade{to{opacity:0;transform:translateY(12px) scale(.96);filter:blur(3px)}}
    @media(max-width:420px){.letter-intro{padding:24px 18px}.letter-intro-inner{gap:20px}.letter-envelope-scene{width:min(86vw,340px);min-height:180px}}
    @media(prefers-reduced-motion:reduce){.letter-intro,.letter-card,.letter-envelope-flap,.letter-seal,.letter-open-button{transition:none!important}.letter-intro.is-opening .letter-envelope{animation:none!important}}

  </style>
</head>
<body>

  <section class="letter-intro" id="letter-intro" aria-label="پاکت دعوت‌نامه">
    <div class="letter-intro-inner">
      <svg class="letter-ornament" viewBox="0 0 120 36" fill="none" aria-hidden="true"><path d="M60 30C48 18 39 5 25 8C16 10 17 22 27 22C35 22 37 13 31 10M60 30C72 18 81 5 95 8C104 10 103 22 93 22C85 22 83 13 89 10M60 30V4M53 12C56 8 58 6 60 4C62 6 64 8 67 12" stroke="currentColor" stroke-width="1.15" stroke-linecap="round"/><circle cx="60" cy="31" r="2" fill="currentColor"/></svg>
      <p class="letter-kicker">یک دعوت عاشقانه برای شما</p>
      <div class="letter-envelope-scene" aria-hidden="true">
        <div class="letter-envelope">
          <div class="letter-envelope-back"></div>
          <div class="letter-card">
            <small>با مهر و عشق</small>
            <strong>امیر <em>و</em> زهرا</strong>
            <small>دعوت‌نامه جشن پیوند</small>
          </div>
          <div class="letter-envelope-pocket"></div>
          <div class="letter-envelope-flap"></div>
          <div class="letter-seal">A&nbsp;Z</div>
          <div class="letter-envelope-outline"></div>
        </div>
      </div>
      <button class="letter-open-button" id="letter-open-button" type="button">باز کردن نامه <span aria-hidden="true">✉</span></button>
      <p class="letter-hint">برای دیدن دعوت‌نامه، روی نامه بزنید</p>
    </div>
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
    (() => {
      const intro = document.getElementById("letter-intro");
      const button = document.getElementById("letter-open-button");
      if (!intro || !button) return;
      let opened = false;
      button.addEventListener("click", () => {
        if (opened) return;
        opened = true;
        intro.classList.add("is-opening");
        button.disabled = true;
        window.setTimeout(() => {
          document.getElementById("invitation")?.classList.add("is-live");
          intro.classList.add("is-hidden");
          window.setTimeout(() => intro.remove(), 900);
        }, 1550);
      });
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
