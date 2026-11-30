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
  <title>دعوت‌نامه عروسی امیر و زهرا</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Vazirmatn:wght@300;400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/static/cinematic.css">
</head>
<body>
  <div class="ambient ambient-one"></div>
  <div class="ambient ambient-two"></div>

  <section class="intro" id="intro" aria-label="پاکت دعوت‌نامه">
    <div class="intro-grain"></div>
    <div class="film-sequence" aria-hidden="true">
      <div class="film-scene film-scene-one">
        <span class="film-kicker">A STORY WRITTEN IN THE STARS</span>
        <strong>بعضی آغازها، برای همیشه‌اند</strong><i>✧</i>
      </div>
      <div class="film-scene film-scene-two">
        <span class="film-kicker">TWO HEARTS · ONE PROMISE</span>
        <strong>{{ groom }} <em>و</em> {{ bride }}</strong><i>✦</i>
      </div>
      <div class="film-scene film-scene-three">
        <span class="film-kicker">SAVE OUR DATE</span>
        <strong>{{ wedding_date }}</strong><small>ساعت {{ wedding_time }}</small><i>✧</i>
      </div>
      <div class="film-scene film-scene-four">
        <span class="film-kicker">YOU ARE INVITED</span>
        <strong>منتظر دیدار شما هستیم</strong><i>❦</i>
      </div>
      <div class="film-vignette"></div>
    </div>
    <div class="intro-copy">
      <span class="overline">A CELEBRATION OF LOVE</span>
      <p>یک دعوت ویژه برای شما</p>
    </div>

    <div class="envelope-scene">
      <div class="envelope-shadow"></div>
      <div class="envelope">
        <div class="envelope-back"></div>
        <div class="letter">
          <span class="letter-kicker">با عشق دعوتید به</span>
          <span class="letter-names">{{ groom }} <i>و</i> {{ bride }}</span>
          <span class="letter-date">{{ wedding_date }}</span>
          <span class="letter-ornament">✦ ✧ ✦</span>
        </div>
        <div class="envelope-pocket"></div>
        <div class="envelope-flap"></div>
        <div class="wax-seal"><span>A <b>&</b> Z</span></div>
        <div class="envelope-front-line"></div>
      </div>
    </div>

    <div class="intro-bottom">
      <div class="intro-names">{{ groom }} <span>×</span> {{ bride }}</div>
      <button class="open-invitation" id="open-invitation" type="button">
        <span>گشودن دعوت‌نامه</span><b>✦</b>
      </button>
      <small>برای ورود، مهر طلایی را بگشایید</small>
    </div>
    <div class="intro-corner corner-top">✧</div>
    <div class="intro-corner corner-bottom">✧</div>
  </section>

  <main class="page" id="page">
    <header class="hero section-shell">
      <span class="eyebrow">A NEW CHAPTER BEGINS</span>
      <div class="hero-ornament">✧ ─── ❦ ─── ✧</div>
      <p class="hero-intro">به نام عشق، به نام آغاز</p>
      <h1 class="hero-names">{{ groom }} <span>و</span> {{ bride }}</h1>
      <p class="hero-message">با مهر و شادی، آغاز زندگی مشترکمان را در کنار شما جشن می‌گیریم.</p>
      <div class="gold-rule"></div>
      <p class="date-line">{{ wedding_date }} <span>·</span> ساعت {{ wedding_time }}</p>
    </header>

    <section class="countdown-section section-shell">
      <span class="eyebrow">SAVE THE DATE</span>
      <h2 class="section-title">تا دیدارمان</h2>
      <div class="countdown" id="countdown" aria-live="off">
        <div class="time-unit"><b>--</b><span>روز</span></div>
        <div class="time-unit"><b>--</b><span>ساعت</span></div>
        <div class="time-unit"><b>--</b><span>دقیقه</span></div>
        <div class="time-unit"><b>--</b><span>ثانیه</span></div>
      </div>
    </section>

    <section class="details-section section-shell">
      <span class="eyebrow">THE WEDDING</span>
      <h2 class="section-title">قرار عاشقانه ما</h2>
      <div class="detail-grid">
        <article class="detail-card">
          <span class="detail-icon">✧</span>
          <span class="detail-label">روز جشن</span>
          <strong>{{ wedding_date }}</strong>
        </article>
        <article class="detail-card">
          <span class="detail-icon">◷</span>
          <span class="detail-label">زمان پذیرایی</span>
          <strong>{{ wedding_time }}</strong>
        </article>
      </div>
      <div class="venue-card">
        <span class="venue-icon">⌖</span>
        <span class="detail-label">میزبان لحظه‌های شیرین ما</span>
        <h3>تالار پذیرایی فریال</h3>
        <p>{{ address }}</p>
        <a class="gold-button" href="{{ map_url }}" target="_blank" rel="noopener noreferrer">مسیریابی تالار <span>↗</span></a>
      </div>
    </section>

    {% if photos %}
    <section class="gallery-section section-shell">
      <span class="eyebrow">OUR MEMORIES</span>
      <h2 class="section-title">قاب‌هایی از خاطره</h2>
      <div class="gallery">
        {% for photo in photos %}<figure><img src="{{ photo }}" alt="خاطره‌ای از امیر و زهرا" loading="lazy"></figure>{% endfor %}
      </div>
    </section>
    {% endif %}

    {% if video_exists %}
    <section class="video-section section-shell">
      <span class="eyebrow">A LITTLE MOMENT</span>
      <h2 class="section-title">لحظه‌های ما</h2>
      <video class="memory-video" controls playsinline preload="metadata">
        <source src="/static/wedding.mp4" type="video/mp4">
      </video>
    </section>
    {% endif %}

    <section class="rsvp-section section-shell">
      <span class="eyebrow">KINDLY REPLY</span>
      <h2 class="section-title">قدم‌رنجه می‌فرمایید؟</h2>
      <p class="section-description">لطفاً ما را از افتخار حضورتان آگاه کنید.</p>
      {% if message %}<div class="form-message">{{ message }}</div>{% endif %}
      <form class="rsvp-form" method="POST" action="/">
        <label for="guest-name">نام و نام خانوادگی</label>
        <input id="guest-name" name="name" maxlength="80" autocomplete="name" required placeholder="نام شما">
        <label for="guest-count">تعداد نفرات</label>
        <select id="guest-count" name="count" required>
          <option value="1">۱ نفر</option><option value="2">۲ نفر</option><option value="3">۳ نفر</option>
          <option value="4">۴ نفر</option><option value="5">۵ نفر</option><option value="6">۶ نفر</option>
        </select>
        <label for="attendance">وضعیت حضور</label>
        <select id="attendance" name="attendance" required>
          <option value="حضور دارم">با افتخار می‌آیم</option>
          <option value="متأسفانه نمی‌توانم بیایم">متأسفانه امکان حضور ندارم</option>
        </select>
        <button class="gold-button submit-button" type="submit">ثبت پاسخ <span>✦</span></button>
      </form>
    </section>

    <footer class="footer section-shell">
      <div class="footer-ornament">❦</div>
      <p>چشم‌انتظار دیدار شماییم</p>
      <strong>{{ groom }} <span>و</span> {{ bride }}</strong>
      <small>با عشق، برای همیشه</small>
    </footer>
  </main>

  {% if music_exists %}
  <audio id="wedding-music" src="/static/music.mp3" loop preload="none"></audio>
  <button class="music-toggle" id="music-toggle" type="button" aria-label="پخش یا توقف موسیقی" title="موسیقی">♫</button>
  {% endif %}

  <script>
    window.WEDDING_CONFIG = { countdownDate: {{ countdown_date | tojson }}, hasMusic: {{ music_exists | tojson }} };
  </script>
  <script src="/static/cinematic.js" defer></script>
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
