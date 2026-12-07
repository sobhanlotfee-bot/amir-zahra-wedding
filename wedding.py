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

@app.after_request
def cache_background_image(response):
    if request.path == "/static/background.png" and response.status_code == 200:
        response.cache_control.public = True
        response.cache_control.max_age = 86400
    return response
app.secret_key = os.environ.get("SECRET_KEY", "replace-this-secret-key")
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
GUESTS_FILE = BASE_DIR / "guests.csv"
logging.basicConfig(level=logging.INFO)

GROOM = "امیر"
BRIDE = "زهرا"
WEDDING_DATE = "چهارشنبه ۲ دی ۱۴۰۵"
WEDDING_TIME = "۱۹:۰۰ الی ۲۲:۰۰"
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
  <link rel="preload" as="audio" href="/static/music.mp3" type="audio/mpeg" fetchpriority="high">
  <link rel="preload" as="image" href="/static/background.png" fetchpriority="high">
  <title>دعوت‌نامه امیر و زهرا</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Markazi+Text:wght@400;500;600;700&family=Noto+Naskh+Arabic:wght@400;500;600;700&family=Noto+Nastaliq+Urdu:wght@400;700&family=Vazirmatn:wght@300;400;500;600&display=swap" rel="stylesheet">
  <style>
    *{box-sizing:border-box}
    html,body{margin:0;min-height:100%;background:#090909;color:#f0d9a7}
    body{font-family:"Markazi Text","Noto Naskh Arabic",serif;font-weight:500;letter-spacing:0;background-image:linear-gradient(rgba(0,0,0,.43),rgba(0,0,0,.56)),url("/static/background.png");background-position:center center;background-size:cover;background-repeat:no-repeat;background-attachment:fixed}
    .invitation{position:relative;z-index:1;display:flex;min-height:100svh;width:100%;align-items:flex-start;justify-content:center;padding:38px 22px 38px;background:transparent;text-align:center}
    .content{width:min(100%,560px);margin:0 auto}
    .eyebrow{font-family:"Noto Nastaliq Urdu",serif;font-size:clamp(16px,4.1vw,19px);font-weight:400;letter-spacing:0;color:#e6c98e;margin:0 0 17px;text-shadow:0 2px 14px rgba(201,167,107,.18)}
    .poem{font-family:"Noto Nastaliq Urdu",serif;font-size:clamp(29px,7vw,36px);font-weight:400;line-height:2.35;color:#f0dfc0;margin:0 auto 12px;text-shadow:0 2px 18px rgba(201,167,107,.18)}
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
    .invitation-body{position:relative;top:44px}
    .invitation{padding-top:38px;padding-bottom:25px}
    @media(max-width:420px){body{background-attachment:scroll}.invitation{padding-left:18px;padding-right:18px}.names{font-size:clamp(40px,10.5vw,52px)}.poem{font-size:clamp(27px,7vw,33px)}.wish,.closing{font-size:17px}}
    .step{opacity:0;transform:translateY(-10px);animation:appear-down 2s cubic-bezier(.22,.61,.36,1) forwards;animation-play-state:paused;will-change:opacity,transform}
    .invitation.is-live .step{animation-play-state:running}
    .s1{animation-delay:.7s}.s2{animation-delay:3.2s}.s3{animation-delay:5.7s}
    .s4{animation-delay:8.2s}.s5{animation-delay:10.7s}.s6{animation-delay:13.2s}
    .s7{animation-delay:15.7s}.s8{animation-delay:18.2s}.s9{animation-delay:20.7s}
    .s10{animation-delay:23.2s}.s11{animation-delay:25.7s}.s12{animation-delay:28.2s}
    .s13{animation-delay:30.7s}.s14{animation-delay:33.2s}
    @keyframes appear-down{to{opacity:1;transform:translateY(0)}}
    @media(prefers-reduced-motion:reduce){.step{opacity:0;transform:translateY(-10px);animation:none}.invitation.is-live .step{opacity:1;transform:none}}
    .music-choice[hidden]{display:none!important}
    .music-choice{position:fixed;inset:0;z-index:50;display:flex;align-items:center;justify-content:center;padding:24px;background:rgba(5,5,5,.88);backdrop-filter:blur(9px)}
    .music-choice-card{width:min(100%,430px);padding:34px 24px;border:1px solid rgba(201,157,80,.55);border-radius:18px;background:linear-gradient(145deg,rgba(30,25,17,.98),rgba(10,10,10,.98));box-shadow:0 18px 70px rgba(0,0,0,.5);text-align:center}
    .music-choice-title{font-family:"Noto Nastaliq Urdu",serif;font-size:clamp(20px,5vw,25px);line-height:2;color:#f0d9a7;margin:0 0 24px}
    .music-choice-actions{display:flex;justify-content:center;gap:12px;flex-wrap:wrap}
    .music-choice-actions button{border:1px solid #c99d50;border-radius:999px;padding:10px 20px;background:rgba(201,157,80,.12);color:#f0d9a7;font-family:"Vazirmatn",sans-serif;font-size:13px;cursor:pointer}
    .music-choice-actions button:first-child{background:#c99d50;color:#17120a}
    .music-choice-actions button:focus-visible{outline:2px solid #f0d9a7;outline-offset:3px}
    .music-toggle{position:fixed;left:18px;bottom:18px;z-index:20;padding:9px 15px;border:1px solid rgba(201,157,80,.65);border-radius:999px;background:rgba(9,9,9,.72);color:#e6c98e;font-family:"Vazirmatn",sans-serif;font-size:12px;cursor:pointer;backdrop-filter:blur(8px)}
    .music-toggle:focus-visible{outline:2px solid #e6c98e;outline-offset:3px}
    .music-status{position:fixed;left:18px;bottom:62px;z-index:20;max-width:min(340px,calc(100vw - 36px));padding:8px 12px;border:1px solid rgba(201,157,80,.45);border-radius:10px;background:rgba(9,9,9,.88);color:#f0d9a7;font:12px/1.8 "Vazirmatn",sans-serif;text-align:right}
    .music-status[hidden]{display:none!important}
    @media(max-height:760px){.invitation{align-items:flex-start;padding-top:38px;padding-bottom:24px}.poem{margin-bottom:10px}.rule{margin:12px auto}.closing{margin-top:12px}}
  

    html:not(.assets-ready) body>*:not(#asset-loader){visibility:hidden}
    #asset-loader{position:fixed;inset:0;z-index:100;display:flex;align-items:center;justify-content:center;background:#090909;color:#e6c98e;font-family:"Noto Nastaliq Urdu",serif;text-align:center;transition:opacity .45s ease,visibility .45s ease}
    #asset-loader .loader-inner{padding:24px}
    #asset-loader .loader-mark{width:34px;height:34px;margin:0 auto 18px;border:2px solid rgba(201,157,80,.25);border-top-color:#c99d50;border-radius:50%;animation:loader-spin .8s linear infinite}
    #asset-loader p{font-size:19px;margin:0}
    html.assets-ready #asset-loader{opacity:0;visibility:hidden;pointer-events:none}
    @keyframes loader-spin{to{transform:rotate(360deg)}}
  </style>
</head>
<body>
  <div id="asset-loader" role="status" aria-live="polite"><div class="loader-inner"><div class="loader-mark"></div><p>در حال آماده‌سازی دعوت‌نامه…</p></div></div>
  <section class="music-choice" id="music-choice" role="dialog" aria-modal="true" aria-labelledby="music-choice-title">
    <div class="music-choice-card">
      <p class="music-choice-title" id="music-choice-title">مایلید لحظات آغاز این دعوت را با نوای موسیقی همراه کنید؟</p>
      <div class="music-choice-actions">
        <button id="music-yes" type="button">بله، با کمال میل</button>
        <button id="music-no" type="button">خیر، ترجیح می‌دهم بدون موسیقی ادامه دهم</button>
      </div>
    </div>
  </section>
  <audio id="wedding-music" src="/static/music.mp3" loop preload="auto"></audio>
  <button id="music-toggle" class="music-toggle" type="button" aria-label="پخش موسیقی">♫ پخش موسیقی</button>
  <div id="music-status" class="music-status" role="status" aria-live="polite" hidden></div>

  <main class="invitation" id="invitation">
    <article class="content">
      <div class="eyebrow step s1">به نامش و در پناهش</div>
      <div class="invitation-body">
        <p class="poem">
          <span class="step s2">خوشا به بخت بلندم که در کنار منی</span>
        </p>
        <div class="rule step s6"></div>
        <h1 class="names step s3">{{ bride }} <span>و</span> {{ groom }}</h1>
        <p class="wish step s4">میزبان شما هستیم در تالار فریال</p>
        <div class="rule step s9"></div>
        <p class="details step s5">چهارشنبه ۲ دی ماه</p>
        <p class="details step s6">ساعت {{ wedding_time }}</p>
        <p class="wish step s7">حضور ارزشمند شما مایه ی افتخار و زیبایی این جشن خواهد بود.</p>
        <p class="closing step s8">چنانچه افتخار میزبانی شما را نداریم ، لطفابه ما اطلاع دهید.</p>
        <a class="map step s9" href="{{ map_url }}" target="_blank" rel="noopener noreferrer">مشاهده مسیر تالار</a>
      </div>
    </article>
  </main>


  <script>
    (() => {
      const finish = () => document.documentElement.classList.add("assets-ready");
      const timeout = new Promise(resolve => setTimeout(resolve, 4500));
      const background = new Promise(resolve => {
        const image = new Image();
        image.onload = () => {
          if (image.decode) image.decode().catch(() => {}).then(resolve);
          else resolve();
        };
        image.onerror = resolve;
        image.src = "/static/background.png";
        if (image.complete) resolve();
      });
      const fonts = document.fonts && document.fonts.ready
        ? Promise.race([document.fonts.ready, timeout])
        : Promise.resolve();
      const audioReady = new Promise(resolve => {
        const audio = document.getElementById("wedding-music");
        if (!audio) return resolve();
        if (audio.readyState >= 3 || audio.error) return resolve();
        audio.addEventListener("canplay", resolve, {once:true});
        audio.addEventListener("error", resolve, {once:true});
      });
      Promise.race([
        Promise.all([background, fonts, Promise.race([audioReady, timeout])]),
        timeout
      ]).then(finish);
    })();
  </script>
  <script>
    (() => {
      const audio = document.getElementById("wedding-music");
      const button = document.getElementById("music-toggle");
      const choice = document.getElementById("music-choice");
      const yes = document.getElementById("music-yes");
      const no = document.getElementById("music-no");
      const invitation = document.getElementById("invitation");
      const status = document.getElementById("music-status");
      if (!audio || !button || !choice || !yes || !no || !invitation || !status) return;

      audio.volume = 1;
      audio.preload = "auto";
      // Begin buffering the music while the visitor is reading the opening prompt.
      audio.load();

      const updateButton = (playing) => {
        button.textContent = playing ? "♫ توقف موسیقی" : "♫ پخش موسیقی";
        button.setAttribute("aria-label", playing ? "توقف موسیقی" : "پخش موسیقی");
      };

      const showStatus = (message) => {
        status.textContent = message;
        status.hidden = !message;
      };

      const enterInvitation = () => {
        choice.hidden = true;
        invitation.classList.add("is-live");
      };

      const startMusic = () => {
        showStatus("در حال آماده‌سازی موسیقی…");
        // Call play() immediately inside the user's click handler to preserve mobile browser user activation.
        let playRequest;
        try {
          playRequest = audio.play();
        } catch (error) {
          handlePlayError(error);
          return;
        }
        Promise.resolve(playRequest).then(() => {
          updateButton(true);
          showStatus("");
        }).catch(handlePlayError);
      };

      const handlePlayError = (error) => {
        updateButton(false);
        if (error && error.name === "NotAllowedError") {
          showStatus("مرورگر اجازه پخش نداد؛ یک‌بار دیگر دکمه «پخش موسیقی» را لمس کنید.");
        } else if (error && error.name === "NotSupportedError") {
          showStatus("فرمت فایل موسیقی در این مرورگر پشتیبانی نمی‌شود.");
        } else {
          showStatus("پخش موسیقی انجام نشد؛ اتصال اینترنت را بررسی و دوباره تلاش کنید.");
        }
      };

      yes.addEventListener("click", () => {
        startMusic();
        enterInvitation();
      });

      no.addEventListener("click", () => {
        audio.pause();
        updateButton(false);
        showStatus("");
        enterInvitation();
      });

      button.addEventListener("click", () => {
        if (audio.paused) {
          startMusic();
        } else {
          audio.pause();
          updateButton(false);
          showStatus("موسیقی متوقف شد.");
        }
      });

      audio.addEventListener("playing", () => {
        updateButton(true);
        showStatus("");
      });
      audio.addEventListener("pause", () => updateButton(false));
      audio.addEventListener("error", () => {
        updateButton(false);
        showStatus("بارگذاری فایل موسیقی ناموفق بود. لطفاً صفحه را تازه‌سازی کنید.");
      });
      audio.addEventListener("ended", () => updateButton(false));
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
