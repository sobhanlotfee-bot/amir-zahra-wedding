import os
import csv
import html
import logging
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from flask import Flask, request, redirect, render_template_string, url_for
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
GUESTS_FILE = BASE_DIR / "guests.csv"

logging.basicConfig(level=logging.INFO)

# -------------------- اطلاعات مراسم --------------------

BRIDE = "زهرا"
GROOM = "امیر"

WEDDING_DATE = "چهارشنبه ۲ دی ۱۴۰۵"
WEDDING_TIME = "۱۹:۰۰ تا ۲۲:۰۰"

ADDRESS = (
    "سمنان، میدان معلم، بلوار بسیج، "
    "جنب ورزشگاه الغدیر، تالار پذیرایی فریال"
)

MAP_URL = (
    "https://www.google.com/maps/dir/?api=1"
    "&destination=35.5868900%2C53.3861140"
    "&travelmode=driving&dir_action=navigate"
)

# تاریخ میلادی مراسم: ۲۳ دسامبر ۲۰۲۶، ساعت ۱۹ به وقت ایران
COUNTDOWN_DATE = "2026-12-23T19:00:00+03:30"

# -------------------- فایل‌های رسانه‌ای --------------------

def existing_static_files(names):
    result = []
    for name in names:
        if (STATIC_DIR / name).is_file():
            result.append("/static/" + quote(name))
    return result


PHOTO_NAMES = [
    "wedding-photo.jpg",
    "photo1.jpg",
    "photo2.jpg",
    "photo3.jpg",
    "photo4.jpg",
    "photo5.jpg",
    "photo6.jpg",
]

VIDEO_EXISTS = (STATIC_DIR / "wedding.mp4").is_file()
MUSIC_EXISTS = (STATIC_DIR / "music.mp3").is_file()

# -------------------- پیام تلگرام --------------------

def send_telegram_message(message):
    token = os.environ.get("BOT_TOKEN")
    chat_id = os.environ.get("ADMIN_CHAT_ID")

    if not token or not chat_id:
        app.logger.info("Telegram credentials are not configured.")
        return False

    try:
        import json
        import urllib.request

        api_url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": message,
        }

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            api_url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with urllib.request.urlopen(req, timeout=10) as response:
            return response.status == 200

    except Exception:
        app.logger.exception("Telegram message failed")
        return False


# -------------------- ذخیره پاسخ مهمان --------------------

def save_guest(name, count, attendance):
    file_exists = GUESTS_FILE.exists()

    with GUESTS_FILE.open(
        "a",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "تاریخ ثبت",
                "نام مهمان",
                "تعداد نفرات",
                "وضعیت حضور",
            ])

        writer.writerow([
            datetime.now().isoformat(timespec="seconds"),
            name,
            count,
            attendance,
        ])


# -------------------- صفحه اصلی --------------------

PAGE = r"""
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1, viewport-fit=cover">

    <meta name="theme-color" content="#F8F1E5">
    <meta name="description"
          content="دعوت‌نامه عروسی امیر و زهرا">

    <title>دعوت‌نامه عروسی امیر و زهرا</title>

    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>

    <link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700;800&display=swap"
          rel="stylesheet">
    <link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&display=swap"
          rel="stylesheet">
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&display=swap"
          rel="stylesheet">

    <style>
    /* =====================================================
       رنگ‌ها و تنظیمات اصلی
    ===================================================== */

    :root {
        --wine: #501426;
        --wine-deep: #28151b;
        --ruby: #762b40;
        --gold: #b88a42;
        --gold-light: #e6ca8c;
        --champagne: #dcc9a8;
        --pearl: #f4ebdd;
        --paper: #fbf5e9;
        --ink: #3a2028;
        --muted: #806b62;
        --shadow: rgba(40, 21, 27, .18);
    }

    * {
        box-sizing: border-box;
    }

    html {
        scroll-behavior: smooth;
        background: var(--wine-deep);
    }

    body {
        margin: 0;
        color: var(--ink);
        font-family: "Vazirmatn", Tahoma, sans-serif;
        background:
            radial-gradient(ellipse at 50% 0%, #fff8eb 0%, transparent 65%),
            var(--pearl);
        overflow-x: hidden;
    }

    body.locked {
        overflow: hidden;
        height: 100dvh;
    }

    button, input, select {
        font: inherit;
    }

    button {
        cursor: pointer;
    }

    img {
        max-width: 100%;
    }

    a {
        color: inherit;
    }

    .nastaliq {
        font-family: "IranNastaliq", "Vazirmatn", serif;
        font-weight: normal;
    }

    @font-face {
        font-family: "IranNastaliq";
        src: url("/static/fonts/IranNastaliq.ttf") format("truetype");
        font-display: swap;
    }

    /* Vazirmatn is the main readable Persian font.
       Register every weight so browsers do not fall back to Tahoma. */
    @font-face {
        font-family: "Vazirmatn";
        src: url("/static/fonts/Vazirmatn-Light.ttf") format("truetype");
        font-weight: 300;
        font-style: normal;
        font-display: swap;
    }
    @font-face {
        font-family: "Vazirmatn";
        src: url("/static/fonts/Vazirmatn-Regular.ttf") format("truetype");
        font-weight: 400;
        font-style: normal;
        font-display: swap;
    }
    @font-face {
        font-family: "Vazirmatn";
        src: url("/static/fonts/Vazirmatn-Medium.ttf") format("truetype");
        font-weight: 500;
        font-style: normal;
        font-display: swap;
    }
    @font-face {
        font-family: "Vazirmatn";
        src: url("/static/fonts/Vazirmatn-SemiBold.ttf") format("truetype");
        font-weight: 600;
        font-style: normal;
        font-display: swap;
    }
    @font-face {
        font-family: "Vazirmatn";
        src: url("/static/fonts/Vazirmatn-Bold.ttf") format("truetype");
        font-weight: 700 900;
        font-style: normal;
        font-display: swap;
    }

    /* =====================================================
       بافت کاغذ و تزئینات
    ===================================================== */

    .paper-texture {
        background-color: var(--paper);
        background-image:
            linear-gradient(rgba(255,255,255,.2), rgba(255,255,255,.2)),
            url("/static/textures/pearl-paper.jpg");
        background-size: cover;
        background-position: center;
    }

    .gold-frame {
        position: relative;
        border: 1px solid rgba(184,138,66,.75);
        border-radius: 25px;
        outline: 1px solid rgba(184,138,66,.25);
        outline-offset: -8px;
        box-shadow:
            0 15px 40px rgba(40,21,27,.10),
            inset 0 0 25px rgba(184,138,66,.07);
    }

    .gold-frame::before {
        content: "";
        position: absolute;
        inset: 9px;
        border: 1px solid rgba(184,138,66,.35);
        border-radius: 18px;
        pointer-events: none;
    }

    .corner-decoration {
        position: absolute;
        width: 65px;
        height: 65px;
        background-image: url("/static/ornaments/gold-corners.png");
        background-size: contain;
        background-repeat: no-repeat;
        pointer-events: none;
        opacity: .8;
    }

    .corner-decoration.top-right {
        top: 5px;
        right: 5px;
    }

    .corner-decoration.top-left {
        top: 5px;
        left: 5px;
        transform: rotate(90deg);
    }

    .corner-decoration.bottom-right {
        bottom: 5px;
        right: 5px;
        transform: rotate(-90deg);
    }

    .corner-decoration.bottom-left {
        bottom: 5px;
        left: 5px;
        transform: rotate(180deg);
    }

    .ornament-divider {
        display: block;
        width: min(250px, 70%);
        height: 38px;
        margin: 18px auto;
        object-fit: contain;
        opacity: .85;
    }

    .gold-text {
        background: linear-gradient(
            110deg,
            #8b642e,
            #e6ca8c,
            #a87831,
            #f0d99f
        );
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
    }

    .small-flower {
        color: var(--gold);
        font-size: 23px;
        text-align: center;
        letter-spacing: 8px;
        margin: 15px 0;
    }

    /* =====================================================
       پاکت تمام صفحه
    ===================================================== */

    #envelope-screen {
        position: fixed;
        inset: 0;
        z-index: 10000;
        width: 100%;
        height: 100vh;
        height: 100dvh;
        overflow: hidden;
        display: grid;
        place-items: center;
        background:
            radial-gradient(ellipse at center, #7a3348 0%, #501426 55%, #28151b 100%);
        transition:
            opacity 1.1s ease,
            visibility 1.1s ease;
    }

    #envelope-screen::before {
        content: "";
        position: absolute;
        inset: 10px;
        border: 1px solid rgba(230,202,140,.7);
        border-radius: 23px;
        box-shadow:
            inset 0 0 0 5px rgba(184,138,66,.12),
            inset 0 0 35px rgba(0,0,0,.2);
        pointer-events: none;
    }

    #envelope-screen::after {
        content: "";
        position: absolute;
        inset: 20px;
        border: 1px solid rgba(230,202,140,.28);
        border-radius: 17px;
        pointer-events: none;
    }

    .envelope-glow {
        position: absolute;
        width: 75vw;
        height: 75vw;
        max-width: 600px;
        max-height: 600px;
        border-radius: 50%;
        background: radial-gradient(
            circle,
            rgba(230,202,140,.14),
            transparent 70%
        );
        animation: glowPulse 5s ease-in-out infinite;
    }

    .envelope {
        position: relative;
        width: 100%;
        height: 100%;
        display: grid;
        place-items: center;
        perspective: 1200px;
    }

    .envelope-paper {
        position: absolute;
        inset: 0;
        background:
            linear-gradient(135deg, rgba(255,255,255,.04), transparent 40%),
            url("/static/textures/burgundy-paper.jpg"),
            linear-gradient(145deg, #6b263b, #3e101f);
        background-size: cover;
        background-position: center;
    }

    .envelope-inner-border {
        position: absolute;
        inset: 31px;
        border: 1px solid rgba(230,202,140,.65);
        border-radius: 17px;
        box-shadow:
            inset 0 0 0 5px rgba(184,138,66,.09),
            0 0 30px rgba(0,0,0,.15);
        pointer-events: none;
    }

    .envelope-inner-border::after {
        content: "";
        position: absolute;
        inset: 8px;
        border: 1px solid rgba(230,202,140,.24);
        border-radius: 12px;
    }

    .envelope-center {
        position: relative;
        z-index: 3;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 20px;
        transition: opacity .7s ease, transform .7s ease;
    }

    .envelope-label {
        color: var(--gold-light);
        font-size: clamp(14px, 3.5vw, 19px);
        letter-spacing: 2px;
        margin-bottom: 24px;
        text-shadow: 0 2px 8px rgba(0,0,0,.4);
    }

    .wax-seal {
        position: relative;
        width: 132px;
        height: 132px;
        border-radius: 50%;
        border: 5px solid #8e3b4e;
        background:
            radial-gradient(circle at 35% 27%, #bd6570, transparent 35%),
            radial-gradient(circle at 65% 70%, #68182e, transparent 60%),
            radial-gradient(circle at center, #8b263d, #4a1022 75%);
        box-shadow:
            0 12px 30px rgba(0,0,0,.4),
            inset 0 5px 10px rgba(255,255,255,.17),
            inset 0 -8px 14px rgba(0,0,0,.25),
            0 0 0 2px rgba(230,202,140,.8),
            0 0 0 7px rgba(184,138,66,.18);
        animation: sealFloat 3.5s ease-in-out infinite;
        display: grid;
        place-items: center;
        border-radius: 48% 52% 47% 53% / 52% 46% 54% 48%;
    }

    .wax-seal::before {
        content: "";
        position: absolute;
        inset: 9px;
        border: 1px solid rgba(230,202,140,.55);
        border-radius: 50%;
    }

    .wax-seal::after {
        content: "";
        position: absolute;
        top: 15px;
        left: 22px;
        width: 34px;
        height: 16px;
        border-radius: 50%;
        background: rgba(255,255,255,.13);
        filter: blur(7px);
        transform: rotate(-30deg);
    }

    .open-hint {
        margin-top: 30px;
        color: #f1dfbd;
        font-size: 13px;
        animation: hintPulse 2s infinite;
    }

    .envelope-flap {
        position: absolute;
        z-index: 4;
        top: 0;
        left: 0;
        width: 100%;
        height: 50%;
        transform-origin: top center;
        background: linear-gradient(160deg, #783149, #501426);
        clip-path: polygon(0 0, 100% 0, 50% 100%);
        border-bottom: 1px solid rgba(230,202,140,.5);
        transition: transform 1.3s cubic-bezier(.7,0,.2,1);
        pointer-events: none;
    }

    .envelope-bottom {
        position: absolute;
        z-index: 2;
        bottom: 0;
        width: 100%;
        height: 53%;
        background: linear-gradient(20deg, #3c101e, #65243a);
        clip-path: polygon(0 100%, 50% 0, 100% 100%);
        opacity: .65;
        pointer-events: none;
    }

    #envelope-screen.opening .envelope-flap {
        transform: rotateX(180deg);
    }

    #envelope-screen.opening .envelope-center {
        opacity: 0;
        transform: translateY(-35px) scale(.8);
    }

    #envelope-screen.opening {
        animation: envelopeDisappear 1.8s 1.1s forwards;
    }

    #envelope-screen.hidden {
        opacity: 0;
        visibility: hidden;
        pointer-events: none;
    }

    /* =====================================================
       محتوای اصلی
    ===================================================== */

    #main-site {
        opacity: 0;
        visibility: hidden;
        transition: opacity 1.2s ease;
    }

    #main-site.visible {
        opacity: 1;
        visibility: visible;
    }

    .main-paper {
        position: relative;
        min-height: 100vh;
        padding: 20px 13px 50px;
        background:
            radial-gradient(ellipse at top, rgba(255,255,255,.8), transparent 65%),
            url("/static/textures/pearl-paper.jpg"),
            var(--pearl);
        background-size: cover;
        background-attachment: fixed;
    }

    .main-paper::before {
        content: "";
        position: fixed;
        z-index: 0;
        inset: 8px;
        border: 1px solid rgba(184,138,66,.5);
        border-radius: 24px;
        pointer-events: none;
    }

    .main-paper::after {
        content: "✧";
        position: fixed;
        z-index: 0;
        top: 12%;
        left: 5%;
        color: rgba(184,138,66,.15);
        font-size: 80px;
        pointer-events: none;
        animation: slowRotate 24s linear infinite;
    }

    .content {
        position: relative;
        z-index: 1;
        width: min(100%, 900px);
        margin: auto;
    }

    .section {
        position: relative;
        padding: clamp(28px, 6vw, 58px) clamp(17px, 5vw, 45px);
        margin: 25px auto;
        overflow: hidden;
        border-radius: 28px;
        background: rgba(251,245,233,.82);
        backdrop-filter: blur(8px);
    }

    .section::after {
        content: "❦";
        position: absolute;
        left: 15px;
        bottom: 5px;
        color: rgba(184,138,66,.14);
        font-size: 75px;
        transform: rotate(-25deg);
        pointer-events: none;
    }

    .section-title {
        text-align: center;
        color: var(--wine);
        font-size: clamp(21px, 5vw, 31px);
        font-weight: 700;
        margin: 0 0 12px;
    }

    .section-subtitle {
        text-align: center;
        color: var(--muted);
        font-size: 14px;
        line-height: 2.2;
    }

    .hero {
        text-align: center;
        padding-top: 65px;
        padding-bottom: 55px;
        background:
            radial-gradient(ellipse at top, rgba(255,255,255,.95), transparent 80%),
            url("/static/textures/pearl-paper.jpg"),
            var(--paper);
    }

    .hero-kicker {
        color: var(--gold);
        font-size: 14px;
        letter-spacing: 2px;
    }

    .hero-names {
        margin: 20px 0 5px;
        color: var(--wine);
        font-size: clamp(42px, 10vw, 75px);
        line-height: 1.8;
        text-shadow: 0 3px 1px rgba(184,138,66,.12);
    }

    .hero-and {
        color: var(--gold);
        font-size: 26px;
        margin: 0 8px;
    }

    .hero-description {
        color: var(--muted);
        line-height: 2.4;
        max-width: 600px;
        margin: 15px auto;
        font-size: 15px;
    }

    .hero-flower {
        font-size: 25px;
        color: var(--gold);
        margin-top: 12px;
    }

    /* =====================================================
       کارت تاریخ
    ===================================================== */

    .date-card {
        width: min(100%, 410px);
        margin: 28px auto 0;
        padding: 25px 20px;
        text-align: center;
        background: linear-gradient(145deg, #fffaf0, #eadbc1);
        border: 1px solid var(--gold);
        border-radius: 25px;
        box-shadow: 0 15px 35px rgba(80,20,38,.12);
        transform-style: preserve-3d;
        transition: transform .6s ease;
    }

    .date-card:hover {
        transform: perspective(800px) rotateX(3deg) rotateY(-3deg);
    }

    .date-card .weekday {
        color: var(--ruby);
        font-size: 17px;
    }

    .date-card .date-number {
        color: var(--wine);
        font-size: 55px;
        line-height: 1.5;
        font-weight: 800;
        text-shadow: 0 3px 0 rgba(184,138,66,.16);
    }

    .date-card .month {
        color: var(--gold);
        font-size: 20px;
        font-weight: 600;
    }

    .date-card .time {
        color: var(--muted);
        margin-top: 10px;
        font-size: 15px;
    }

    /* =====================================================
       شمارش معکوس و مه تعاملی
    ===================================================== */

    .countdown-card {
        position: relative;
        width: min(100%, 680px);
        margin: 28px auto 0;
        padding: 25px 15px 30px;
        border-radius: 25px;
        background:
            linear-gradient(145deg, #fff9ed, #e9d8bd);
        border: 1px solid var(--gold);
        box-shadow: 0 15px 35px rgba(80,20,38,.12);
        overflow: hidden;
    }

    .countdown-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 8px;
        direction: rtl;
    }

    .count-unit {
        padding: 13px 3px;
        border: 1px solid rgba(184,138,66,.45);
        border-radius: 17px;
        background: rgba(255,255,255,.5);
    }

    .count-number {
        display: block;
        font-size: clamp(22px, 6vw, 37px);
        font-weight: 800;
        color: var(--wine);
        font-variant-numeric: tabular-nums;
    }

    .count-label {
        display: block;
        color: var(--muted);
        font-size: 12px;
        margin-top: 4px;
    }

    .fog-wrap {
        position: relative;
        margin-top: 22px;
        border-radius: 18px;
        overflow: hidden;
        border: 1px solid rgba(184,138,66,.55);
        min-height: 112px;
        background: linear-gradient(145deg, #f8edda, #e8d4b5);
        touch-action: pan-y;
    }

    .fog-message {
        min-height: 112px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-direction: column;
        text-align: center;
        padding: 18px;
        color: var(--wine);
        line-height: 2.1;
    }

    .fog-message strong {
        font-size: 18px;
    }

    .fog-message span {
        font-size: 12px;
        color: var(--muted);
    }

    #fog-canvas {
        position: absolute;
        inset: 0;
        z-index: 3;
        width: 100%;
        height: 100%;
        display: block;
        cursor: crosshair;
        touch-action: pan-y;
    }

    .fog-instruction {
        position: absolute;
        z-index: 4;
        bottom: 7px;
        left: 0;
        right: 0;
        text-align: center;
        font-size: 10px;
        color: rgba(80,20,38,.72);
        pointer-events: none;
        text-shadow: 0 1px 3px white;
    }

    /* =====================================================
       گالری عکس
    ===================================================== */

    .gallery-grid {
        display: grid;
        grid-template-columns: 1fr;
        gap: 23px;
        margin-top: 28px;
    }

    .gallery-item {
        position: relative;
        overflow: hidden;
        padding: 10px;
        border-radius: 23px;
        background: linear-gradient(145deg, #f9f0df, #d9c19a);
        border: 1px solid var(--gold);
        box-shadow:
            0 14px 30px rgba(40,21,27,.16),
            inset 0 0 0 3px rgba(255,255,255,.45);
        cursor: pointer;
        transition: transform .5s ease, box-shadow .5s ease;
    }

    .gallery-item:hover {
        transform: translateY(-6px) scale(1.01);
        box-shadow: 0 22px 40px rgba(40,21,27,.2);
    }

    .gallery-item img {
        display: block;
        width: 100%;
        aspect-ratio: 4 / 3;
        max-height: 620px;
        object-fit: cover;
        border-radius: 16px;
        border: 1px solid rgba(184,138,66,.5);
        background: #e8d9c2;
    }

    .gallery-item::after {
        content: "✧";
        position: absolute;
        top: 15px;
        right: 18px;
        color: #f4dfae;
        font-size: 25px;
        text-shadow: 0 2px 8px rgba(0,0,0,.5);
        pointer-events: none;
    }

    .gallery-caption {
        text-align: center;
        color: var(--wine);
        padding: 12px 5px 4px;
        font-size: 13px;
    }

    #lightbox {
        position: fixed;
        z-index: 11000;
        inset: 0;
        display: none;
        align-items: center;
        justify-content: center;
        padding: 15px;
        background: rgba(20,8,13,.94);
        backdrop-filter: blur(8px);
    }

    #lightbox.show {
        display: flex;
    }

    #lightbox img {
        max-width: 100%;
        max-height: 85vh;
        object-fit: contain;
        border-radius: 18px;
        border: 2px solid var(--gold);
        box-shadow: 0 15px 60px rgba(0,0,0,.5);
    }

    .lightbox-close {
        position: absolute;
        top: 20px;
        left: 20px;
        width: 44px;
        height: 44px;
        border-radius: 50%;
        border: 1px solid var(--gold);
        color: var(--gold-light);
        background: var(--wine);
        font-size: 24px;
    }

    /* =====================================================
       ویدئو
    ===================================================== */

    .video-frame {
        padding: 10px;
        margin-top: 25px;
        border-radius: 23px;
        border: 1px solid var(--gold);
        background: linear-gradient(145deg, #f8edda, #d9c19a);
        box-shadow: 0 15px 35px rgba(40,21,27,.13);
    }

    .video-frame video {
        width: 100%;
        display: block;
        max-height: 600px;
        border-radius: 16px;
        background: #1b1014;
    }

    /* =====================================================
       آدرس و نقشه
    ===================================================== */

    .address-card {
        position: relative;
        text-align: center;
        padding: 28px 18px;
        margin-top: 25px;
        border: 1px solid var(--gold);
        border-radius: 23px;
        background:
            linear-gradient(145deg, rgba(255,255,255,.65), rgba(220,201,168,.4));
        box-shadow: 0 12px 28px rgba(40,21,27,.1);
    }

    .address-icon {
        color: var(--gold);
        font-size: 35px;
    }

    .address-text {
        color: var(--wine);
        line-height: 2.4;
        margin: 10px 0 20px;
        font-size: 15px;
    }

    .gold-button {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        min-height: 48px;
        padding: 11px 24px;
        border-radius: 30px;
        border: 1px solid #d6b66e;
        color: #fff6e6;
        text-decoration: none;
        background: linear-gradient(135deg, #762b40, #501426);
        box-shadow:
            0 6px 15px rgba(80,20,38,.2),
            inset 0 1px 0 rgba(255,255,255,.2);
        transition: transform .3s ease, box-shadow .3s ease;
    }

    .gold-button:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 22px rgba(80,20,38,.28);
    }

    /* =====================================================
       فرم پاسخ به دعوت‌نامه
    ===================================================== */

    .rsvp-form {
        width: min(100%, 550px);
        margin: 25px auto 0;
        padding: 22px;
        border-radius: 24px;
        border: 1px solid var(--gold);
        background: linear-gradient(145deg, #fffaf0, #eadbc1);
        box-shadow: 0 14px 30px rgba(40,21,27,.12);
    }

    .form-group {
        margin-bottom: 17px;
    }

    .form-group label {
        display: block;
        color: var(--wine);
        font-size: 14px;
        margin-bottom: 8px;
    }

    .form-control {
        display: block;
        width: 100%;
        min-height: 49px;
        border: 1px solid rgba(184,138,66,.65);
        border-radius: 14px;
        padding: 10px 13px;
        outline: none;
        background: rgba(255,255,255,.78);
        color: var(--ink);
        transition: border-color .25s, box-shadow .25s;
    }

    .form-control:focus {
        border-color: var(--wine);
        box-shadow: 0 0 0 3px rgba(184,138,66,.16);
    }

    .rsvp-submit {
        width: 100%;
        min-height: 52px;
        border: 1px solid var(--gold-light);
        border-radius: 30px;
        color: #fff7e8;
        font-weight: 700;
        background: linear-gradient(135deg, #762b40, #501426);
        box-shadow: 0 8px 20px rgba(80,20,38,.2);
        transition: transform .25s ease;
    }

    .rsvp-submit:hover {
        transform: translateY(-2px);
    }

    .flash-message {
        padding: 13px;
        margin: 15px 0;
        text-align: center;
        border-radius: 15px;
        color: var(--wine);
        border: 1px solid var(--gold);
        background: #f8edd8;
        line-height: 2;
    }

    /* =====================================================
       پایان صفحه
    ===================================================== */

    .footer {
        text-align: center;
        padding: 35px 10px 15px;
        color: var(--muted);
        line-height: 2.4;
        font-size: 13px;
    }

    .footer-heart {
        color: var(--ruby);
        font-size: 22px;
    }

    /* =====================================================
       افکت ورود بخش‌ها
    ===================================================== */

    .reveal {
        opacity: 0;
        transform: translateY(35px);
        transition:
            opacity .9s ease,
            transform .9s cubic-bezier(.2,.7,.2,1);
    }

    .reveal.visible {
        opacity: 1;
        transform: translateY(0);
    }

    .sparkle {
        position: fixed;
        z-index: 2;
        pointer-events: none;
        width: 4px;
        height: 4px;
        border-radius: 50%;
        background: var(--gold);
        box-shadow: 0 0 10px 3px rgba(184,138,66,.3);
        animation: sparkleFloat 7s linear infinite;
        opacity: .45;
    }

    /* =====================================================
       انیمیشن‌ها
    ===================================================== */

    @keyframes glowPulse {
        0%, 100% { transform: scale(.9); opacity: .5; }
        50% { transform: scale(1.1); opacity: 1; }
    }

    @keyframes sealFloat {
        0%, 100% { transform: translateY(0) rotate(-2deg); }
        50% { transform: translateY(-8px) rotate(2deg); }
    }

    @keyframes hintPulse {
        0%, 100% { opacity: .55; }
        50% { opacity: 1; }
    }

    @keyframes envelopeDisappear {
        to {
            opacity: 0;
            visibility: hidden;
        }
    }

    @keyframes slowRotate {
        to { transform: rotate(335deg); }
    }

    @keyframes sparkleFloat {
        0% {
            transform: translateY(0) scale(.5);
            opacity: 0;
        }
        20% { opacity: .55; }
        80% { opacity: .35; }
        100% {
            transform: translateY(-100vh) scale(1.3);
            opacity: 0;
        }
    }

    /* =====================================================
       نمایشگرهای بزرگ‌تر
    ===================================================== */

    @media (min-width: 650px) {
        .main-paper {
            padding: 35px 25px 70px;
        }

        .gallery-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }

        .gallery-item img {
            aspect-ratio: 4 / 3;
        }

        .section {
            margin: 35px auto;
        }
    }

    @media (max-width: 380px) {
        .countdown-grid {
            gap: 5px;
        }

        .count-unit {
            padding: 10px 2px;
        }

        .count-label {
            font-size: 10px;
        }

        .wax-seal {
            width: 115px;
            height: 115px;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        *,
        *::before,
        *::after {
            scroll-behavior: auto !important;
            animation-duration: .01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: .01ms !important;
        }

        .reveal {
            opacity: 1;
            transform: none;
        }
    }
    

    /* =====================================================
       CINEMATIC ROYAL EDITION — visual direction upgrade
       Pure CSS treatment; keeps existing RSVP/media behavior.
    ===================================================== */
    :root {
        --wine: #501426;
        --wine-deep: #1c0b12;
        --ruby: #762b40;
        --gold: #c39a55;
        --gold-light: #f0d9a5;
        --champagne: #dcc9a8;
        --pearl: #f4ebdd;
        --paper: #fbf5e9;
    }

    html { background: #17080e; }
    body {
        background: #17080e;
        color: var(--pearl);
    }
    body::before {
        content: "";
        position: fixed;
        inset: 0;
        z-index: 20;
        pointer-events: none;
        opacity: .12;
        background-image:
            repeating-linear-gradient(0deg, rgba(255,255,255,.035) 0 1px, transparent 1px 3px),
            repeating-linear-gradient(90deg, rgba(0,0,0,.035) 0 1px, transparent 1px 4px);
        mix-blend-mode: soft-light;
    }
    body::after {
        content: "";
        position: fixed;
        inset: 0;
        z-index: 19;
        pointer-events: none;
        background: radial-gradient(ellipse at center, transparent 45%, rgba(15,4,9,.42) 100%);
    }

    #envelope-screen {
        background:
            radial-gradient(ellipse at 50% 38%, rgba(173,91,105,.26), transparent 38%),
            radial-gradient(ellipse at center, #69283d 0%, #3b1020 58%, #17080e 100%);
    }
    #envelope-screen::before {
        inset: 13px;
        border: 1px solid rgba(240,217,165,.88);
        border-radius: 30px;
        box-shadow:
            inset 0 0 0 5px rgba(195,154,85,.14),
            inset 0 0 0 9px rgba(240,217,165,.08),
            inset 0 0 70px rgba(0,0,0,.26),
            0 0 35px rgba(0,0,0,.25);
    }
    #envelope-screen::after {
        inset: 24px;
        border: 1px solid rgba(240,217,165,.35);
        border-radius: 23px;
    }
    .envelope-paper {
        background:
            radial-gradient(ellipse at 50% 50%, rgba(220,170,133,.12), transparent 55%),
            repeating-linear-gradient(135deg, rgba(255,255,255,.018) 0 2px, transparent 2px 7px),
            url("/static/textures/burgundy-velvet.jpg"),
            linear-gradient(145deg, #70283e, #2b0d18);
        background-size: cover;
        background-position: center;
    }
    .envelope-inner-border {
        inset: 39px;
        border: 1px solid rgba(240,217,165,.78);
        border-radius: 25px;
        box-shadow: inset 0 0 0 7px rgba(195,154,85,.10), 0 0 45px rgba(0,0,0,.18);
    }
    .envelope-inner-border::before,
    .envelope-inner-border::after {
        content: "✦";
        position: absolute;
        color: rgba(240,217,165,.82);
        font-size: 25px;
        text-shadow: 0 0 16px rgba(240,217,165,.5);
    }
    .envelope-inner-border::before { top: -15px; left: 50%; transform: translateX(-50%); }
    .envelope-inner-border::after { bottom: -15px; left: 50%; transform: translateX(-50%); }
    .wax-seal {
        width: clamp(138px, 34vw, 178px);
        height: clamp(138px, 34vw, 178px);
        border-width: 7px;
        box-shadow:
            0 22px 55px rgba(0,0,0,.48),
            inset 0 7px 15px rgba(255,255,255,.2),
            inset 0 -12px 20px rgba(0,0,0,.3),
            0 0 0 2px #e6c98b,
            0 0 0 9px rgba(195,154,85,.22),
            0 0 55px rgba(230,190,123,.24);
    }
    .envelope-label {
        font-size: clamp(19px, 4vw, 27px);
        text-shadow: 0 3px 18px rgba(0,0,0,.65);
    }
    .open-hint { font-size: 14px; letter-spacing: .4px; }

    .main-paper {
        min-height: 100vh;
        padding: clamp(18px, 4vw, 48px) clamp(10px, 2vw, 24px) 70px;
        background:
            radial-gradient(ellipse at 50% 0%, rgba(255,250,239,.95), transparent 55%),
            radial-gradient(ellipse at 0% 45%, rgba(184,138,66,.12), transparent 35%),
            radial-gradient(ellipse at 100% 72%, rgba(118,43,64,.10), transparent 34%),
            url("/static/textures/pearl-paper.jpg"),
            #f4ebdd;
        background-size: cover;
        background-attachment: fixed;
    }
    .main-paper::before {
        inset: 10px;
        border: 1px solid rgba(184,138,66,.72);
        border-radius: 30px;
        box-shadow:
            inset 0 0 0 5px rgba(184,138,66,.10),
            inset 0 0 0 9px rgba(184,138,66,.07),
            0 0 35px rgba(40,21,27,.08);
    }
    .content {
        width: min(100%, 1120px);
        padding: 0 clamp(2px, 1vw, 12px);
    }
    .section {
        isolation: isolate;
        min-height: clamp(440px, 66svh, 760px);
        display: flex;
        flex-direction: column;
        justify-content: center;
        padding: clamp(38px, 7vw, 82px) clamp(20px, 6vw, 76px);
        margin: clamp(22px, 4vw, 48px) auto;
        border-radius: clamp(24px, 4vw, 42px);
        border: 1px solid rgba(184,138,66,.88);
        outline: 1px solid rgba(255,255,255,.55);
        outline-offset: -8px;
        box-shadow:
            0 24px 70px rgba(40,12,22,.18),
            0 5px 18px rgba(40,12,22,.08),
            inset 0 0 0 1px rgba(255,255,255,.55),
            inset 0 0 65px rgba(184,138,66,.10);
        backdrop-filter: blur(12px);
        transform-style: preserve-3d;
    }
    .section::before {
        content: "";
        position: absolute;
        z-index: -1;
        inset: 10px;
        border: 1px solid rgba(184,138,66,.34);
        border-radius: inherit;
        pointer-events: none;
        background:
            radial-gradient(circle at 0 0, rgba(184,138,66,.13), transparent 24%),
            radial-gradient(circle at 100% 100%, rgba(184,138,66,.11), transparent 25%);
    }
    .section::after {
        content: "❦";
        z-index: 0;
        left: 22px;
        bottom: 12px;
        color: rgba(184,138,66,.20);
        font-size: clamp(62px, 10vw, 112px);
        filter: drop-shadow(0 2px 5px rgba(184,138,66,.12));
        transform: rotate(-25deg);
    }
    .section:nth-of-type(odd) {
        color: #f7ead7;
        background:
            radial-gradient(ellipse at 50% 0%, rgba(151,73,91,.52), transparent 55%),
            linear-gradient(145deg, rgba(92,29,49,.98), rgba(35,12,22,.99));
        border-color: rgba(224,190,124,.9);
        box-shadow:
            0 30px 80px rgba(34,8,18,.30),
            inset 0 0 0 1px rgba(255,255,255,.08),
            inset 0 0 100px rgba(0,0,0,.20);
    }
    .section:nth-of-type(odd)::before {
        border-color: rgba(230,202,140,.34);
        background:
            radial-gradient(ellipse at 50% 50%, rgba(230,202,140,.07), transparent 65%),
            linear-gradient(135deg, rgba(255,255,255,.035), transparent 45%);
    }
    .section:nth-of-type(odd) .section-title,
    .section:nth-of-type(odd) .hero-names { color: #f8e9cf; }
    .section:nth-of-type(odd) .section-subtitle,
    .section:nth-of-type(odd) .hero-description { color: rgba(250,235,216,.78); }
    .section:nth-of-type(odd) .hero-kicker,
    .section:nth-of-type(odd) .hero-flower { color: #e6c98e; }
    .section:nth-of-type(even) {
        background:
            radial-gradient(ellipse at 50% 0%, rgba(255,255,255,.98), transparent 70%),
            linear-gradient(145deg, rgba(255,250,240,.97), rgba(232,215,188,.96));
    }
    .section-title {
        font-size: clamp(28px, 5.5vw, 43px);
        line-height: 1.7;
        letter-spacing: .2px;
        text-shadow: 0 3px 18px rgba(184,138,66,.16);
    }
    .section-subtitle {
        max-width: 680px;
        margin: 0 auto 24px;
        font-size: clamp(14px, 2vw, 17px);
        line-height: 2.1;
    }
    .hero {
        min-height: min(88svh, 900px);
        text-align: center;
        background:
            radial-gradient(ellipse at 50% 35%, rgba(146,66,85,.54), transparent 48%),
            linear-gradient(150deg, #69283e, #260d19) !important;
        border-radius: clamp(28px, 5vw, 48px);
        padding-top: clamp(70px, 12vh, 120px);
        padding-bottom: clamp(70px, 12vh, 120px);
    }
    .hero::after {
        content: "✧";
        top: 8%;
        bottom: auto;
        left: 50%;
        transform: translateX(-50%);
        color: rgba(239,213,161,.42);
        font-size: clamp(65px, 11vw, 110px);
        animation: royalPulse 5s ease-in-out infinite;
    }
    .hero-names {
        font-size: clamp(58px, 12vw, 108px);
        line-height: 1.5;
        margin: 18px 0;
        text-shadow: 0 8px 32px rgba(0,0,0,.28), 0 0 28px rgba(240,217,165,.16);
    }
    .hero-and { color: #e6c98e; font-size: .55em; }
    .hero-description {
        max-width: 650px;
        font-size: clamp(15px, 2.1vw, 19px);
        line-height: 2.5;
    }
    .ornament-divider {
        width: min(330px, 72%);
        height: 54px;
        filter: drop-shadow(0 2px 8px rgba(230,202,140,.25));
    }
    .small-flower { color: #d6b36e; }
    .gold-frame {
        border-radius: inherit;
        border-color: rgba(213,174,105,.92);
        outline-color: rgba(255,255,255,.22);
    }
    .corner-decoration {
        width: clamp(48px, 8vw, 92px);
        height: clamp(48px, 8vw, 92px);
        opacity: .95;
        filter: drop-shadow(0 2px 7px rgba(184,138,66,.22));
    }

    .date-card,
    .countdown-card,
    .address-card,
    .rsvp-form,
    .gallery-item,
    .video-frame {
        border-radius: 26px !important;
        box-shadow: 0 18px 45px rgba(25,7,14,.18), inset 0 0 0 1px rgba(255,255,255,.5);
    }
    .date-card {
        width: min(100%, 500px);
        padding: clamp(28px, 5vw, 48px);
        border: 1px solid #c59a58;
        background:
            radial-gradient(ellipse at 50% 0%, #fffdf7, transparent 75%),
            linear-gradient(145deg, #f8edda, #e4cfaa);
    }
    .date-card .date-number {
        font-size: clamp(66px, 11vw, 94px);
        line-height: 1.35;
    }
    .countdown-card {
        width: min(100%, 760px);
        padding: clamp(22px, 4vw, 38px);
        border: 1px solid #c59a58;
        background:
            radial-gradient(ellipse at 50% 0%, rgba(255,255,255,.96), transparent 70%),
            linear-gradient(145deg, #f8efdf, #e5d1ad);
    }
    .countdown-grid { gap: clamp(7px, 2vw, 16px); }
    .count-unit {
        padding: clamp(15px, 3vw, 25px) 5px;
        border-radius: 20px;
        background: linear-gradient(145deg, rgba(255,255,255,.85), rgba(235,218,187,.72));
        border: 1px solid rgba(184,138,66,.55);
        box-shadow: inset 0 1px 0 white, 0 8px 20px rgba(80,20,38,.08);
    }
    .count-number { font-size: clamp(28px, 7vw, 48px); }
    .gallery-grid { gap: clamp(18px, 3vw, 30px); }
    .gallery-item {
        padding: 9px;
        background: linear-gradient(145deg, #f9efd9, #b88a42 55%, #f7e6c2);
        border: 1px solid #a97936;
        box-shadow: 0 18px 40px rgba(25,7,14,.22), inset 0 0 0 2px rgba(255,255,255,.65);
        transform: translateZ(0);
        transition: transform .7s cubic-bezier(.2,.8,.2,1), box-shadow .7s ease;
    }
    .gallery-item:hover {
        transform: translateY(-8px) rotate(-.5deg);
        box-shadow: 0 28px 55px rgba(25,7,14,.28), inset 0 0 0 2px rgba(255,255,255,.8);
    }
    .gallery-item img {
        border-radius: 19px;
        aspect-ratio: 4 / 3;
        object-fit: cover;
        filter: saturate(.92) contrast(1.04);
    }
    .gallery-caption {
        color: #5a2635;
        font-size: 14px;
        padding: 14px 8px 9px;
        letter-spacing: .3px;
    }
    .video-frame {
        padding: 10px;
        border: 1px solid #c59a58;
        background: linear-gradient(145deg, #f9efd9, #b88a42);
        overflow: hidden;
    }
    .video-frame video { border-radius: 19px; display: block; width: 100%; }
    .address-card {
        padding: clamp(25px, 5vw, 42px);
        border: 1px solid rgba(184,138,66,.6);
        background: linear-gradient(145deg, #fffaf0, #ead8b8);
    }
    .address-icon { color: #9c6d32; font-size: 48px; }
    .address-text { font-size: clamp(15px, 2vw, 18px); line-height: 2.3; }
    .gold-button, .rsvp-submit {
        border-radius: 999px !important;
        border: 1px solid #e8cc91;
        background: linear-gradient(120deg, #7b2b43, #4b1428 55%, #8c3a50);
        box-shadow: 0 12px 28px rgba(58,13,29,.24), inset 0 1px 0 rgba(255,255,255,.2);
        transition: transform .3s ease, box-shadow .3s ease, filter .3s ease;
    }
    .gold-button:hover, .rsvp-submit:hover {
        transform: translateY(-3px);
        filter: brightness(1.12);
        box-shadow: 0 18px 35px rgba(58,13,29,.32);
    }
    .rsvp-form {
        padding: clamp(20px, 4vw, 34px);
        background: linear-gradient(145deg, rgba(255,250,240,.96), rgba(235,219,190,.94));
        border: 1px solid rgba(184,138,66,.62);
    }
    .form-control {
        border-radius: 16px !important;
        border: 1px solid rgba(184,138,66,.55);
        background: rgba(255,255,255,.8);
        min-height: 52px;
    }
    .footer {
        padding: 70px 20px 50px;
        margin: 35px auto 0;
        text-align: center;
        color: #f5e6cd;
        border-radius: 35px;
        background: linear-gradient(145deg, #68283d, #260d19);
        border: 1px solid rgba(184,138,66,.8);
        box-shadow: 0 22px 60px rgba(25,7,14,.22), inset 0 0 0 7px rgba(184,138,66,.08);
    }
    .footer .nastaliq { color: #f0d9a5 !important; }
    .footer-heart { color: #d9a6a4; }

    .reveal {
        opacity: 0;
        transform: translateY(65px) scale(.975);
        filter: blur(7px);
        transition:
            opacity 1.1s cubic-bezier(.2,.7,.2,1),
            transform 1.2s cubic-bezier(.2,.7,.2,1),
            filter 1.2s ease;
    }
    .reveal.visible {
        opacity: 1;
        transform: translateY(0) scale(1);
        filter: blur(0);
    }
    .sparkle {
        z-index: 18;
        width: 4px;
        height: 4px;
        background: #f0d9a5;
        box-shadow: 0 0 8px 2px rgba(230,202,140,.55), 0 0 18px rgba(230,202,140,.3);
    }
    #lightbox {
        backdrop-filter: blur(18px);
        background: rgba(18,5,11,.96);
    }
    #lightbox-image {
        border: 8px solid #c39a55;
        border-radius: 26px;
        box-shadow: 0 30px 90px rgba(0,0,0,.55), inset 0 0 0 2px #f0d9a5;
    }

    @keyframes royalPulse {
        0%, 100% { opacity: .55; transform: translateX(-50%) scale(.94); }
        50% { opacity: 1; transform: translateX(-50%) scale(1.08); }
    }
    @media (max-width: 600px) {
        .main-paper { padding: 13px 8px 42px; }
        .main-paper::before { inset: 5px; border-radius: 21px; }
        .section {
            min-height: 54svh;
            margin: 19px auto;
            padding: 48px 19px;
            border-radius: 27px;
        }
        .hero { min-height: 82svh; padding: 75px 20px; }
        .hero-names { font-size: clamp(55px, 15vw, 82px); }
        .section::after { font-size: 66px; }
        .gallery-grid { grid-template-columns: 1fr !important; }
        .gallery-item img { aspect-ratio: 4 / 3; max-height: 560px; }
        .countdown-grid { gap: 6px; }
        .count-unit { border-radius: 15px; }
        .count-number { font-size: clamp(23px, 7vw, 35px); }
    }
    @media (prefers-reduced-motion: reduce) {
        .reveal { opacity: 1; transform: none; filter: none; }
        body::before, .hero::after { animation: none !important; }
    }

    

    /* =====================================================
       Layout correction: semantic sections, no order-based styling
    ===================================================== */
    .section {
        min-height: 0;
        display: block;
        justify-content: initial;
        padding: clamp(30px, 5vw, 58px) clamp(18px, 5vw, 52px);
        margin: clamp(20px, 3vw, 34px) auto;
        color: var(--ink);
        background:
            radial-gradient(ellipse at 50% 0%, rgba(255,255,255,.98), transparent 72%),
            linear-gradient(145deg, rgba(255,250,240,.98), rgba(235,220,194,.96));
        border-color: rgba(184,138,66,.78);
        box-shadow:
            0 18px 48px rgba(40,12,22,.13),
            inset 0 0 0 1px rgba(255,255,255,.55),
            inset 0 0 42px rgba(184,138,66,.07);
    }
    .section::before {
        z-index: 0;
        pointer-events: none;
    }
    .section::after {
        z-index: 0;
        pointer-events: none;
        opacity: .48;
        font-size: clamp(48px, 7vw, 78px);
    }
    .section > * {
        position: relative;
        z-index: 1;
    }
    .section .section-title { color: var(--wine); }
    .section .section-subtitle { color: var(--muted); }
    .section .hero-kicker,
    .section .hero-flower { color: var(--gold); }
    .section .hero-description { color: var(--muted); }

    /* Only the opening scene is intentionally full-screen and dark. */
    .section.hero {
        display: flex;
        flex-direction: column;
        justify-content: center;
        min-height: min(88svh, 900px);
        color: #f7ead7;
        background:
            radial-gradient(ellipse at 50% 35%, rgba(146,66,85,.54), transparent 48%),
            linear-gradient(150deg, #69283e, #260d19) !important;
        padding-top: clamp(70px, 12vh, 120px);
        padding-bottom: clamp(70px, 12vh, 120px);
    }
    .section.hero .section-title,
    .section.hero .hero-names { color: #f8e9cf; }
    .section.hero .hero-description { color: rgba(250,235,216,.82); }
    .section.hero .hero-kicker,
    .section.hero .hero-flower { color: #e6c98e; }

    /* Date and countdown: compact feature panels, not giant empty scenes. */
    .section:has(.date-card),
    .section:has(.countdown-card),
    .section:has(.address-card) {
        min-height: 0;
    }
    .date-card { margin-top: 20px; }
    .countdown-card { margin-top: 20px; }

    /* Gallery keeps its own natural height as photos are added or removed. */
    .section:has(.gallery-grid) {
        min-height: 0;
        display: block;
    }
    .gallery-grid {
        align-items: start;
        margin-top: 24px;
    }
    .gallery-item { align-self: start; }

    /* Video, address and RSVP are content-led sections. */
    .section:has(.video-frame),
    .section:has(.rsvp-form) {
        min-height: 0;
        display: block;
    }
    .video-frame { margin-top: 24px; }
    .address-card { margin-top: 24px; }
    .rsvp-form { margin-top: 24px; }

    .footer {
        min-height: 0;
    }

    @media (max-width: 600px) {
        .section {
            min-height: 0;
            display: block;
            margin: 18px auto;
            padding: 38px 18px;
        }
        .section.hero {
            display: flex;
            min-height: 82svh;
            padding: 72px 18px;
        }
        .section::after {
            font-size: 52px;
            opacity: .35;
        }
        .gallery-grid { grid-template-columns: 1fr !important; }
    }

    
    /* =====================================================
       LIGHT CREAM EDITION — complete palette replacement
    ===================================================== */
    :root {
        --wine: #786247;
        --wine-deep: #594632;
        --ruby: #A88758;
        --gold: #B99A68;
        --gold-light: #D9C39B;
        --champagne: #E8DCC8;
        --pearl: #FFFDF8;
        --paper: #F8F1E5;
        --ink: #594A3B;
        --muted: #8A7967;
        --shadow: rgba(91, 71, 48, .12);
    }

    html, body {
        background: #F8F1E5 !important;
        color: var(--ink) !important;
    }
    body::after { background: none !important; }
    body::before { opacity: .07 !important; }

    #envelope-screen {
        background:
            radial-gradient(ellipse at 50% 35%, rgba(255,255,255,.98), transparent 58%),
            linear-gradient(145deg, #FFFDF8 0%, #F4EBDD 55%, #E8DCC8 100%) !important;
    }
    #envelope-screen::before {
        border-color: rgba(185,154,104,.82) !important;
        box-shadow: inset 0 0 0 5px rgba(185,154,104,.10),
                    inset 0 0 0 9px rgba(255,255,255,.45),
                    0 0 28px rgba(91,71,48,.08) !important;
    }
    #envelope-screen::after {
        border-color: rgba(185,154,104,.42) !important;
    }
    .envelope-paper {
        background:
            radial-gradient(ellipse at 50% 45%, rgba(255,255,255,.45), transparent 68%),
            repeating-linear-gradient(135deg, rgba(170,143,104,.035) 0 2px, transparent 2px 8px),
            linear-gradient(145deg, #FFFDF8 0%, #F8F1E5 52%, #EADCC7 100%) !important;
    }
    .envelope-inner-border {
        border-color: rgba(185,154,104,.75) !important;
        box-shadow: inset 0 0 0 7px rgba(185,154,104,.08),
                    0 0 35px rgba(91,71,48,.08) !important;
    }
    .envelope-inner-border::before,
    .envelope-inner-border::after {
        color: #B99A68 !important;
        text-shadow: 0 0 12px rgba(185,154,104,.22) !important;
    }
    .envelope-flap {
        background: linear-gradient(160deg, #FFFDF8, #EDE0CD) !important;
        border-bottom-color: rgba(185,154,104,.55) !important;
    }
    .envelope-bottom {
        background: linear-gradient(20deg, #E6D7C1, #F8F1E5) !important;
        opacity: .9 !important;
    }
    .envelope-label {
        color: #786247 !important;
        text-shadow: 0 1px 5px rgba(255,255,255,.75) !important;
    }
    .open-hint { color: #786247 !important; }
    .wax-seal {
        border-color: #C5A979 !important;
        background:
            radial-gradient(circle at 34% 25%, #FFF9E9, transparent 36%),
            radial-gradient(circle at 65% 72%, #C8AD7E, transparent 62%),
            radial-gradient(circle at center, #E9D8B8, #B99A68 82%) !important;
        box-shadow: 0 12px 30px rgba(91,71,48,.20),
                    inset 0 5px 10px rgba(255,255,255,.55),
                    inset 0 -8px 14px rgba(91,71,48,.13),
                    0 0 0 2px rgba(185,154,104,.85),
                    0 0 0 7px rgba(185,154,104,.14) !important;
    }
    .wax-seal::before { border-color: rgba(255,253,248,.72) !important; }

    .main-paper {
        background:
            radial-gradient(ellipse at 50% 0%, rgba(255,255,255,.98), transparent 60%),
            radial-gradient(ellipse at 0% 45%, rgba(217,195,155,.16), transparent 36%),
            radial-gradient(ellipse at 100% 72%, rgba(232,220,200,.22), transparent 35%),
            url("/static/textures/pearl-paper.jpg"),
            #F8F1E5 !important;
    }
    .main-paper::before {
        border-color: rgba(185,154,104,.58) !important;
        box-shadow: inset 0 0 0 5px rgba(185,154,104,.08),
                    inset 0 0 0 9px rgba(185,154,104,.045),
                    0 0 30px rgba(91,71,48,.05) !important;
    }
    .main-paper::after { color: rgba(185,154,104,.13) !important; }

    .section,
    .section:nth-of-type(odd),
    .section:nth-of-type(even) {
        color: var(--ink) !important;
        background:
            radial-gradient(ellipse at 50% 0%, rgba(255,255,255,.98), transparent 72%),
            linear-gradient(145deg, rgba(255,253,248,.98), rgba(244,235,221,.96)) !important;
        border-color: rgba(185,154,104,.72) !important;
        box-shadow: 0 18px 48px rgba(91,71,48,.10),
                    inset 0 0 0 1px rgba(255,255,255,.75),
                    inset 0 0 42px rgba(185,154,104,.055) !important;
    }
    .section::before,
    .section:nth-of-type(odd)::before {
        border-color: rgba(185,154,104,.28) !important;
        background:
            radial-gradient(circle at 0 0, rgba(217,195,155,.12), transparent 24%),
            radial-gradient(circle at 100% 100%, rgba(217,195,155,.10), transparent 25%) !important;
    }
    .section::after { color: rgba(185,154,104,.16) !important; }
    .section .section-title,
    .section .hero-names { color: #786247 !important; }
    .section .section-subtitle,
    .section .hero-description { color: #8A7967 !important; }
    .section .hero-kicker,
    .section .hero-flower,
    .hero-and { color: #B99A68 !important; }

    .section.hero {
        color: var(--ink) !important;
        background:
            radial-gradient(ellipse at 50% 28%, rgba(255,255,255,.98), transparent 58%),
            linear-gradient(145deg, #FFFDF8, #F3E9D9) !important;
        border-color: rgba(185,154,104,.78) !important;
    }
    .section.hero .section-title,
    .section.hero .hero-names { color: #786247 !important; }
    .section.hero .hero-description { color: #81705E !important; }
    .section.hero .hero-kicker,
    .section.hero .hero-flower { color: #B99A68 !important; }
    .hero::after { color: rgba(185,154,104,.24) !important; }

    .date-card,
    .countdown-card,
    .rsvp-form {
        background: linear-gradient(145deg, #FFFDF8, #F0E5D3) !important;
        border-color: rgba(185,154,104,.72) !important;
        box-shadow: 0 14px 34px rgba(91,71,48,.09),
                    inset 0 1px 0 rgba(255,255,255,.9) !important;
    }
    .date-card .weekday,
    .date-card .date-number,
    .count-number { color: #786247 !important; }
    .date-card .month,
    .hero-kicker { color: #B99A68 !important; }
    .count-unit {
        background: linear-gradient(145deg, #FFFEFA, #F4EBDD) !important;
        border-color: rgba(185,154,104,.42) !important;
        box-shadow: inset 0 1px 0 #fff, 0 6px 16px rgba(91,71,48,.055) !important;
    }
    .fog-wrap {
        background: linear-gradient(145deg, #F8F1E5, #E8DCC8) !important;
        border-color: rgba(185,154,104,.48) !important;
    }
    .fog-instruction { color: rgba(89,74,59,.78) !important; }

    .gallery-item,
    .video-frame {
        background: linear-gradient(145deg, #FFFDF8, #E8DCC8) !important;
        border-color: #B99A68 !important;
        box-shadow: 0 16px 36px rgba(91,71,48,.12),
                    inset 0 0 0 2px rgba(255,255,255,.8) !important;
    }
    .gallery-caption { color: #786247 !important; }
    .gallery-item img { background: #F0E5D3 !important; }
    .video-frame video { background: #E8DCC8 !important; }

    .address-card {
        background: linear-gradient(145deg, #FFFDF8, #F0E5D3) !important;
        border-color: rgba(185,154,104,.65) !important;
        box-shadow: 0 12px 28px rgba(91,71,48,.08) !important;
    }
    .address-icon { color: #B99A68 !important; }
    .address-text { color: #786247 !important; }

    .gold-button,
    .rsvp-submit {
        color: #594632 !important;
        border-color: #B99A68 !important;
        background: linear-gradient(135deg, #E8D7B8, #C6A875 58%, #E9DCC5) !important;
        box-shadow: 0 8px 20px rgba(91,71,48,.13),
                    inset 0 1px 0 rgba(255,255,255,.65) !important;
    }
    .gold-button:hover,
    .rsvp-submit:hover {
        filter: brightness(1.04) !important;
        box-shadow: 0 12px 25px rgba(91,71,48,.17) !important;
    }
    .form-group label { color: #786247 !important; }
    .form-control {
        color: #594A3B !important;
        background: rgba(255,253,248,.92) !important;
        border-color: rgba(185,154,104,.55) !important;
    }
    .form-control:focus {
        border-color: #B99A68 !important;
        box-shadow: 0 0 0 3px rgba(185,154,104,.14) !important;
    }
    .flash-message {
        color: #786247 !important;
        background: #F4EBDD !important;
        border-color: #B99A68 !important;
    }

    .footer {
        color: #786247 !important;
        background: linear-gradient(145deg, #FFFDF8, #EFE3D0) !important;
        border-color: rgba(185,154,104,.72) !important;
        box-shadow: 0 18px 42px rgba(91,71,48,.09),
                    inset 0 0 0 6px rgba(185,154,104,.07) !important;
    }
    .footer .nastaliq { color: #786247 !important; }
    .footer-heart { color: #B99A68 !important; }
    .small-flower { color: #B99A68 !important; }

    #lightbox {
        background: rgba(61,48,35,.90) !important;
    }
    #lightbox-image {
        border-color: #C6A875 !important;
        box-shadow: 0 25px 70px rgba(50,38,25,.35),
                    inset 0 0 0 2px #FFFDF8 !important;
    }
    .lightbox-close {
        color: #594632 !important;
        background: #F8F1E5 !important;
        border-color: #B99A68 !important;
    }
    .sparkle {
        background: #D9C39B !important;
        box-shadow: 0 0 8px 2px rgba(185,154,104,.38),
                    0 0 16px rgba(185,154,104,.22) !important;
    }

    
    /* =====================================================
       PEACOCK & CHAMPAGNE EDITION — refreshed visual palette
    ===================================================== */
    :root {
        --wine: #0B4544 !important;
        --wine-deep: #082D30 !important;
        --ruby: #176B68 !important;
        --gold: #C99D50 !important;
        --gold-light: #F1D89B !important;
        --champagne: #E5C98F !important;
        --pearl: #FFF8EC !important;
        --paper: #F7EFDF !important;
        --ink: #173F3D !important;
        --muted: #647A72 !important;
        --shadow: rgba(8,45,48,.16) !important;
    }

    html, body { background: #082D30 !important; color: #173F3D !important; }
    body::after {
        background: radial-gradient(ellipse at center, transparent 48%, rgba(5,31,33,.20) 100%) !important;
    }
    #envelope-screen {
        background:
            radial-gradient(ellipse at 50% 35%, rgba(74,157,143,.34), transparent 42%),
            radial-gradient(ellipse at center, #176B68 0%, #0B4544 54%, #082D30 100%) !important;
    }
    #envelope-screen::before {
        border-color: rgba(241,216,155,.9) !important;
        box-shadow: inset 0 0 0 5px rgba(201,157,80,.18),
                    inset 0 0 0 10px rgba(241,216,155,.08),
                    inset 0 0 60px rgba(0,0,0,.18) !important;
    }
    #envelope-screen::after { border-color: rgba(241,216,155,.48) !important; }
    .envelope-paper {
        background:
            radial-gradient(ellipse at 50% 50%, rgba(255,248,236,.16), transparent 58%),
            repeating-linear-gradient(135deg, rgba(255,255,255,.025) 0 2px, transparent 2px 8px),
            linear-gradient(145deg, #176B68, #0B4544 56%, #082D30) !important;
    }
    .envelope-inner-border { border-color: rgba(241,216,155,.8) !important; }
    .envelope-inner-border::after { border-color: rgba(241,216,155,.36) !important; }
    .envelope-inner-border::before,
    .envelope-inner-border::after { color: #F1D89B !important; }
    .envelope-label { color: #FFF4D9 !important; }
    .open-hint { color: #F9EAC8 !important; }

    .wax-seal {
        border-color: #D8B66F !important;
        background:
            radial-gradient(circle at 34% 25%, #B9E0C9, transparent 36%),
            radial-gradient(circle at 65% 72%, #176B68, transparent 62%),
            radial-gradient(circle at center, #3B9382, #0B4544 82%) !important;
        box-shadow: 0 18px 42px rgba(0,0,0,.32),
                    inset 0 6px 12px rgba(255,255,255,.24),
                    inset 0 -9px 16px rgba(0,0,0,.22),
                    0 0 0 2px #F1D89B,
                    0 0 0 8px rgba(201,157,80,.24) !important;
    }
    .wax-seal::before { border-color: rgba(255,248,236,.65) !important; }

    /* چهار لَت واقعی پاکت؛ از بالا، پایین، چپ و راست باز می‌شوند. */
    .envelope-center { z-index: 8 !important; }
    .envelope-flap {
        z-index: 5 !important;
        background: linear-gradient(160deg, #2A8278, #0B4544) !important;
        border-bottom-color: rgba(241,216,155,.7) !important;
        transform-origin: top center;
        backface-visibility: visible;
    }
    .envelope-bottom {
        z-index: 3 !important;
        height: 53% !important;
        background: linear-gradient(20deg, #082D30, #176B68) !important;
        opacity: 1 !important;
        transform-origin: bottom center;
        transition: transform 1.25s cubic-bezier(.7,0,.2,1);
    }
    .envelope-left, .envelope-right {
        position: absolute;
        top: 0;
        width: 51%;
        height: 100%;
        pointer-events: none;
        transition: transform 1.25s cubic-bezier(.7,0,.2,1);
        backface-visibility: visible;
    }
    .envelope-left {
        z-index: 4;
        left: 0;
        transform-origin: left center;
        clip-path: polygon(0 0, 100% 50%, 0 100%);
        background: linear-gradient(90deg, #082D30, #176B68);
    }
    .envelope-right {
        z-index: 4;
        right: 0;
        transform-origin: right center;
        clip-path: polygon(100% 0, 0 50%, 100% 100%);
        background: linear-gradient(270deg, #082D30, #176B68);
    }
    #envelope-screen.opening .envelope-flap { transform: rotateX(180deg); }
    #envelope-screen.opening .envelope-bottom { transform: rotateX(-180deg); }
    #envelope-screen.opening .envelope-left { transform: rotateY(-180deg); }
    #envelope-screen.opening .envelope-right { transform: rotateY(180deg); }

    .main-paper {
        background:
            radial-gradient(ellipse at 50% 0%, rgba(255,255,255,.96), transparent 62%),
            radial-gradient(ellipse at 0% 40%, rgba(74,157,143,.13), transparent 34%),
            radial-gradient(ellipse at 100% 75%, rgba(201,157,80,.12), transparent 36%),
            linear-gradient(145deg, #FFF8EC, #F2E7D4) !important;
    }
    .main-paper::before { border-color: rgba(201,157,80,.7) !important; }
    .section, .section:nth-of-type(odd), .section:nth-of-type(even) {
        color: #173F3D !important;
        background: linear-gradient(145deg, rgba(255,252,244,.98), rgba(241,231,211,.97)) !important;
        border-color: rgba(201,157,80,.82) !important;
        box-shadow: 0 18px 48px rgba(8,45,48,.12),
                    inset 0 0 0 1px rgba(255,255,255,.8),
                    inset 0 0 42px rgba(201,157,80,.07) !important;
    }
    .section::before { border-color: rgba(201,157,80,.34) !important; }
    .section::after { color: rgba(23,107,104,.14) !important; }
    .section .section-title, .section .hero-names { color: #0B4544 !important; }
    .section .section-subtitle, .section .hero-description { color: #647A72 !important; }
    .section .hero-kicker, .section .hero-flower, .hero-and,
    .small-flower { color: #B88B42 !important; }

    .section.hero {
        color: #FFF8EC !important;
        background:
            radial-gradient(ellipse at 50% 25%, rgba(74,157,143,.34), transparent 58%),
            linear-gradient(145deg, #176B68, #082D30) !important;
        border-color: rgba(226,194,126,.95) !important;
    }
    .section.hero .section-title, .section.hero .hero-names { color: #FFF4D9 !important; }
    .section.hero .hero-description { color: rgba(255,248,236,.86) !important; }
    .section.hero .hero-kicker, .section.hero .hero-flower { color: #F1D89B !important; }

    .date-card, .countdown-card, .rsvp-form {
        background: linear-gradient(145deg, #FFFCF4, #EFE1C7) !important;
        border-color: rgba(201,157,80,.78) !important;
        box-shadow: 0 14px 34px rgba(8,45,48,.10),
                    inset 0 1px 0 #fff !important;
    }
    .date-card .weekday, .date-card .date-number, .count-number { color: #0B4544 !important; }
    .date-card .month { color: #B88B42 !important; }
    .count-unit {
        background: linear-gradient(145deg, #FFFDF8, #F2E8D6) !important;
        border-color: rgba(201,157,80,.5) !important;
    }
    .fog-wrap {
        display: block;
        min-height: 0 !important;
        margin-top: 22px;
        padding: 10px;
        border-radius: 20px;
        background: linear-gradient(145deg, #F7EBD4, #E8D4B2) !important;
        border-color: rgba(184,139,66,.72) !important;
        touch-action: none !important;
    }
    .fog-wrap .countdown-grid { position: relative; z-index: 1; }
    #fog-canvas { z-index: 3 !important; touch-action: none !important; }
    .fog-instruction {
        z-index: 4 !important;
        bottom: 4px !important;
        color: rgba(23,63,61,.86) !important;
        font-weight: 600;
        text-shadow: 0 1px 5px rgba(255,255,255,.95) !important;
    }

    .gallery-item, .video-frame {
        background: linear-gradient(145deg, #FFF9EA, #DCC69B) !important;
        border-color: #C99D50 !important;
    }
    .gallery-caption, .address-text, .form-group label { color: #0B4544 !important; }
    .address-card {
        background: linear-gradient(145deg, #FFFCF4, #EFE1C7) !important;
        border-color: rgba(201,157,80,.75) !important;
    }
    .address-icon { color: #B88B42 !important; }
    .gold-button, .rsvp-submit {
        color: #FFF8EC !important;
        border-color: #E7C77F !important;
        background: linear-gradient(125deg, #238276, #0B4544 58%, #082D30) !important;
        box-shadow: 0 10px 24px rgba(8,45,48,.22),
                    inset 0 1px 0 rgba(255,255,255,.2) !important;
    }
    .form-control {
        color: #173F3D !important;
        background: rgba(255,252,244,.96) !important;
        border-color: rgba(201,157,80,.58) !important;
    }
    .footer {
        color: #FFF4D9 !important;
        background: linear-gradient(145deg, #176B68, #082D30) !important;
        border-color: rgba(241,216,155,.8) !important;
    }
    .footer .nastaliq { color: #FFF4D9 !important; }
    .footer-heart { color: #F1D89B !important; }
    #lightbox { background: rgba(5,31,33,.94) !important; }
    #lightbox-image { border-color: #D2AA61 !important; }
    .lightbox-close { color: #0B4544 !important; background: #FFF8EC !important; }

    @media (max-width: 600px) {
        .envelope-inner-border { inset: 25px !important; }
        .wax-seal { width: 128px !important; height: 128px !important; }
        .fog-wrap { padding: 7px; }
        .fog-wrap .count-unit { padding: 13px 2px; }
    }

    
    /* Premium four-direction opening + personalized wax seal */
    .envelope { perspective: 1800px !important; transform-style: preserve-3d; }
    .envelope-flap {
        z-index: 7 !important;
        transform-origin: 50% 0% !important;
        backface-visibility: hidden;
        filter: drop-shadow(0 10px 12px rgba(5,31,33,.22));
        will-change: transform;
    }
    .envelope-bottom {
        z-index: 5 !important;
        transform-origin: 50% 100% !important;
        backface-visibility: hidden;
        filter: drop-shadow(0 -10px 12px rgba(5,31,33,.20));
        will-change: transform;
    }
    .envelope-left {
        z-index: 6 !important;
        transform-origin: 0% 50% !important;
        backface-visibility: hidden;
        filter: drop-shadow(10px 0 12px rgba(5,31,33,.20));
        will-change: transform;
    }
    .envelope-right {
        z-index: 6 !important;
        transform-origin: 100% 50% !important;
        backface-visibility: hidden;
        filter: drop-shadow(-10px 0 12px rgba(5,31,33,.20));
        will-change: transform;
    }
    #envelope-screen.opening .envelope-flap { transform: rotateX(-178deg) !important; }
    #envelope-screen.opening .envelope-bottom { transform: rotateX(178deg) !important; }
    #envelope-screen.opening .envelope-left { transform: rotateY(-178deg) !important; }
    #envelope-screen.opening .envelope-right { transform: rotateY(178deg) !important; }

    .wax-seal {
        isolation: isolate;
        overflow: visible !important;
        position: relative;
        display: grid !important;
        place-items: center !important;
        color: #FFF4D9 !important;
        border: 0 !important;
        background:
            radial-gradient(ellipse at 32% 21%, rgba(255,255,255,.52) 0 5%, transparent 26%),
            radial-gradient(ellipse at 68% 78%, rgba(4,49,47,.52), transparent 49%),
            radial-gradient(circle at 42% 34%, #56A99A 0%, #258579 34%, #12645F 68%, #084744 100%) !important;
        box-shadow:
            0 20px 34px rgba(3,34,34,.38),
            inset 0 4px 8px rgba(255,255,255,.38),
            inset 0 -12px 18px rgba(0,35,34,.36),
            inset 0 0 0 2px rgba(242,216,157,.9),
            0 0 0 5px rgba(201,157,80,.23),
            0 0 0 7px rgba(255,246,218,.72),
            0 0 35px rgba(201,157,80,.22) !important;
        clip-path: polygon(50% 0%,58% 3%,66% 1%,72% 7%,81% 7%,85% 15%,94% 20%,93% 29%,100% 37%,96% 46%,100% 54%,94% 62%,95% 71%,87% 77%,84% 86%,75% 88%,68% 96%,59% 94%,50% 100%,41% 95%,32% 98%,25% 91%,16% 89%,12% 80%,4% 74%,7% 64%,0% 56%,4% 47%,1% 38%,7% 30%,6% 21%,15% 16%,19% 8%,29% 8%,36% 2%,44% 4%);
        transition: transform .35s ease, filter .35s ease;
    }
    .wax-seal::before {
        content: "";
        position: absolute;
        z-index: -1;
        inset: 12%;
        border: 1px solid rgba(255,239,197,.62) !important;
        border-radius: 50%;
        box-shadow: inset 0 0 16px rgba(0,40,38,.22), 0 0 12px rgba(255,255,255,.10);
        pointer-events: none;
    }
    .wax-seal::after {
        content: "";
        position: absolute;
        z-index: 2;
        top: 13%;
        left: 20%;
        width: 35%;
        height: 15%;
        border-radius: 50%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,.52), transparent);
        filter: blur(5px);
        transform: rotate(-32deg);
        pointer-events: none;
    }
    .wax-initials {
        position: relative;
        z-index: 4;
        display: block;
        direction: rtl;
        color: #FFF2D0;
        font-family: "IranNastaliq", "Noto Naskh Arabic", serif;
        font-size: clamp(43px, 11vw, 61px);
        font-weight: 700;
        line-height: 1;
        letter-spacing: 1px;
        padding: 0 8px 8px;
        text-shadow:
            0 2px 1px rgba(0,35,34,.58),
            0 -1px 1px rgba(255,255,255,.36),
            0 0 12px rgba(255,239,197,.18);
        pointer-events: none;
    }
    .wax-seal:hover { transform: scale(1.045) rotate(-2deg); filter: brightness(1.08); }
    .wax-seal:active { transform: scale(.97); }
    @media (max-width: 380px) {
        .wax-initials { font-size: 45px; }
    }

    
    /* Countdown typography and generous layout */
    .countdown-heading {
        font-size: clamp(30px, 6vw, 46px) !important;
        line-height: 1.9 !important;
        margin-bottom: 12px !important;
        color: #0B4544 !important;
        text-shadow: 0 3px 16px rgba(201,157,80,.18);
    }
    .countdown-intro {
        max-width: 720px !important;
        margin: 0 auto 30px !important;
        font-size: clamp(15px, 2.4vw, 19px) !important;
        line-height: 2.3 !important;
    }
    .section:has(.countdown-card) {
        padding: clamp(38px, 7vw, 72px) clamp(18px, 5vw, 56px) !important;
    }
    .countdown-card {
        width: min(100%, 850px) !important;
        margin: 32px auto 0 !important;
        padding: clamp(18px, 4vw, 36px) !important;
        border-radius: 30px !important;
    }
    .fog-wrap {
        min-height: 0 !important;
        padding: clamp(14px, 3vw, 24px) !important;
        border-radius: 25px !important;
        overflow: hidden !important;
    }
    .fog-wrap .countdown-grid {
        min-height: 190px;
        display: grid !important;
        grid-template-columns: repeat(4, minmax(0, 1fr)) !important;
        align-items: stretch;
        gap: clamp(9px, 2vw, 18px) !important;
        padding-bottom: 18px;
    }
    .fog-wrap .count-unit {
        min-width: 0;
        min-height: 160px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        padding: 18px 8px !important;
        border-radius: 22px !important;
        background: linear-gradient(150deg, #FFFEFA, #F0E3CC) !important;
        border: 1px solid rgba(184,139,66,.58) !important;
        box-shadow: inset 0 2px 0 rgba(255,255,255,.95),
                    0 10px 24px rgba(8,45,48,.08) !important;
    }
    .fog-wrap .count-number {
        font-family: "Amiri", "Noto Naskh Arabic", serif !important;
        font-size: clamp(44px, 7vw, 66px) !important;
        font-weight: 700 !important;
        line-height: 1.35 !important;
        letter-spacing: 1px;
        color: #0B4544 !important;
        font-variant-numeric: lining-nums;
        text-shadow: 0 2px 0 rgba(201,157,80,.16);
    }
    .fog-wrap .count-label {
        margin-top: 9px !important;
        font-family: "Vazirmatn", Tahoma, sans-serif !important;
        font-size: clamp(13px, 2vw, 16px) !important;
        font-weight: 600 !important;
        color: #8A6A3F !important;
    }
    #fog-canvas { border-radius: 18px !important; }
    .fog-instruction {
        bottom: 7px !important;
        font-size: 11px !important;
        letter-spacing: .1px;
    }
    @media (max-width: 600px) {
        .countdown-heading { font-size: 31px !important; }
        .countdown-intro { margin-bottom: 23px !important; }
        .countdown-card { padding: 13px !important; }
        .fog-wrap { padding: 12px !important; }
        .fog-wrap .countdown-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
            min-height: 300px;
            gap: 11px !important;
            padding-bottom: 22px;
        }
        .fog-wrap .count-unit { min-height: 132px; padding: 12px 5px !important; }
        .fog-wrap .count-number { font-size: clamp(48px, 13vw, 64px) !important; }
        .fog-wrap .count-label { font-size: 14px !important; }
    }


    /* =====================================================
       IVORY & CHAMPAGNE — final visual direction
       Inspired by the user's ivory envelope reference.
    ===================================================== */
    :root {
        --wine: #786247 !important;
        --wine-deep: #594632 !important;
        --ruby: #A88758 !important;
        --gold: #B99A68 !important;
        --gold-light: #D9C39B !important;
        --champagne: #E8DCC8 !important;
        --pearl: #FFFDF8 !important;
        --paper: #F8F1E5 !important;
        --ink: #594A3B !important;
        --muted: #8A7967 !important;
        --shadow: rgba(91,71,48,.12) !important;
    }

    html, body {
        background: #F8F1E5 !important;
        color: #594A3B !important;
    }
    body::after {
        background: radial-gradient(ellipse at center, transparent 70%, rgba(108,83,52,.055) 100%) !important;
    }
    #envelope-screen {
        background:
            radial-gradient(ellipse at 50% 45%, rgba(255,255,255,.92), transparent 58%),
            linear-gradient(145deg, #F1E5D2, #FFFDF8 48%, #E8D9C2) !important;
    }
    #envelope-screen::before {
        border-color: rgba(185,154,104,.82) !important;
        box-shadow: inset 0 0 0 5px rgba(185,154,104,.09),
                    inset 0 0 0 10px rgba(255,255,255,.58),
                    0 0 28px rgba(91,71,48,.08) !important;
    }
    #envelope-screen::after { border-color: rgba(185,154,104,.42) !important; }
    .envelope-paper {
        background:
            radial-gradient(ellipse at 50% 45%, rgba(255,255,255,.65), transparent 65%),
            repeating-linear-gradient(135deg, rgba(170,143,104,.035) 0 1px, transparent 1px 7px),
            linear-gradient(145deg, #FFFDF8, #F8F1E5 56%, #EADCC7) !important;
    }
    .envelope-inner-border {
        inset: 23px !important;
        border-color: rgba(185,154,104,.76) !important;
        border-radius: 22px !important;
        box-shadow: inset 0 0 0 6px rgba(185,154,104,.07),
                    0 0 32px rgba(91,71,48,.07) !important;
    }
    .envelope-inner-border::after {
        border-color: rgba(185,154,104,.34) !important;
        border-radius: 16px !important;
    }
    .envelope-inner-border::before,
    .envelope-inner-border::after { color: #B99A68 !important; }
    .envelope-label {
        color: #786247 !important;
        text-shadow: 0 1px 5px rgba(255,255,255,.85) !important;
    }
    .open-hint { color: #786247 !important; }

    /* Cream paper flaps, each one opens away from the center. */
    .envelope-flap {
        background:
            radial-gradient(ellipse at 50% 15%, rgba(255,255,255,.75), transparent 65%),
            linear-gradient(160deg, #FFFDF8, #EDE0CD) !important;
        border-bottom: 1px solid rgba(185,154,104,.58) !important;
        filter: drop-shadow(0 8px 10px rgba(91,71,48,.13));
        transition: transform 1.35s cubic-bezier(.2,.72,.16,1) .12s !important;
    }
    .envelope-bottom {
        background: linear-gradient(20deg, #E6D7C1, #F8F1E5) !important;
        opacity: 1 !important;
        transition: transform 1.35s cubic-bezier(.2,.72,.16,1) .30s !important;
    }
    .envelope-left, .envelope-right {
        background: linear-gradient(90deg, #E9DCC8, #FFFDF8 55%, #F1E6D5) !important;
        transition: transform 1.35s cubic-bezier(.2,.72,.16,1) .20s !important;
        filter: drop-shadow(0 0 10px rgba(91,71,48,.12));
    }
    .envelope-right {
        background: linear-gradient(270deg, #E9DCC8, #FFFDF8 55%, #F1E6D5) !important;
    }
    #envelope-screen.opening .envelope-flap { transform: rotateX(-178deg) !important; }
    #envelope-screen.opening .envelope-bottom { transform: rotateX(178deg) !important; }
    #envelope-screen.opening .envelope-left { transform: rotateY(-178deg) !important; }
    #envelope-screen.opening .envelope-right { transform: rotateY(178deg) !important; }
    #envelope-screen.opening .envelope-center {
        opacity: 0 !important;
        transform: scale(.72) translateY(12px) !important;
        transition: opacity .42s ease, transform .55s ease !important;
    }

    /* A pearl wax seal that visibly cracks before the envelope opens. */
    .wax-seal {
        color: #806B4B !important;
        border: 0 !important;
        background:
            radial-gradient(ellipse at 31% 22%, rgba(255,255,255,.94) 0 5%, transparent 28%),
            radial-gradient(ellipse at 68% 78%, rgba(171,143,100,.32), transparent 52%),
            radial-gradient(circle at 42% 35%, #FFFDF7 0%, #EADCC5 55%, #C8AD7E 100%) !important;
        box-shadow:
            0 17px 32px rgba(91,71,48,.22),
            inset 0 5px 12px rgba(255,255,255,.9),
            inset 0 -10px 18px rgba(134,104,64,.18),
            0 0 0 2px rgba(185,154,104,.88),
            0 0 0 7px rgba(255,253,248,.82),
            0 0 0 9px rgba(185,154,104,.18) !important;
        clip-path: polygon(50% 0%,58% 3%,66% 1%,72% 7%,81% 7%,85% 15%,94% 20%,93% 29%,100% 37%,96% 46%,100% 54%,94% 62%,95% 71%,87% 77%,84% 86%,75% 88%,68% 96%,59% 94%,50% 100%,41% 95%,32% 98%,25% 91%,16% 89%,12% 80%,4% 74%,7% 64%,0% 56%,4% 47%,1% 38%,7% 30%,6% 21%,15% 16%,19% 8%,29% 8%,36% 2%,44% 4%);
        animation: sealFloat 3.5s ease-in-out infinite;
    }
    .wax-seal::before {
        border-color: rgba(185,154,104,.45) !important;
        box-shadow: inset 0 0 14px rgba(185,154,104,.12);
    }
    .wax-seal::after {
        background: linear-gradient(90deg, transparent, rgba(255,255,255,.92), transparent) !important;
    }
    .wax-initials {
        color: #9B7C4F !important;
        font-family: "Cormorant Garamond", Georgia, serif !important;
        font-size: clamp(47px, 12vw, 68px) !important;
        font-weight: 600 !important;
        letter-spacing: 3px !important;
        direction: ltr !important;
        line-height: 1 !important;
        padding: 0 8px 5px !important;
        text-shadow: 0 1px 0 #fff, 0 2px 3px rgba(91,71,48,.18) !important;
    }
    .wax-shard {
        position: absolute;
        z-index: 6;
        display: block;
        width: 34%;
        height: 36%;
        opacity: 0;
        pointer-events: none;
        background: linear-gradient(145deg, #FFFDF7, #D8C4A1);
        box-shadow: 0 4px 9px rgba(91,71,48,.18);
    }
    .shard-one { top: 4%; left: 10%; clip-path: polygon(0 0,100% 12%,54% 100%,20% 65%); }
    .shard-two { top: 8%; right: 7%; clip-path: polygon(20% 0,100% 0,76% 100%,0 58%); }
    .shard-three { bottom: 5%; left: 7%; clip-path: polygon(0 18%,85% 0,100% 80%,20% 100%); }
    .shard-four { bottom: 4%; right: 9%; clip-path: polygon(20% 0,100% 28%,70% 100%,0 76%); }
    .wax-seal {
        clip-path: none !important;
        border-radius: 48% 52% 47% 53% / 52% 46% 54% 48% !important;
    }
    .wax-seal.seal-breaking {
        animation: waxImpact .62s cubic-bezier(.2,.8,.2,1) both !important;
    }
    .wax-seal.seal-broken .wax-initials { opacity: 0; transform: scale(.65); transition: .18s ease; }
    .wax-seal.seal-broken .wax-shard { opacity: 1; }
    .wax-seal.seal-broken .shard-one { animation: waxShardOne .9s ease-out forwards; }
    .wax-seal.seal-broken .shard-two { animation: waxShardTwo .9s ease-out forwards; }
    .wax-seal.seal-broken .shard-three { animation: waxShardThree .9s ease-out forwards; }
    .wax-seal.seal-broken .shard-four { animation: waxShardFour .9s ease-out forwards; }

    /* All sections stay in the same pearl-paper family. */
    .main-paper {
        background:
            radial-gradient(ellipse at 50% 0%, rgba(255,255,255,.98), transparent 62%),
            radial-gradient(ellipse at 0% 40%, rgba(217,195,155,.15), transparent 36%),
            radial-gradient(ellipse at 100% 76%, rgba(232,220,200,.22), transparent 36%),
            linear-gradient(145deg, #FFFDF8, #F4EBDD 65%, #F8F1E5) !important;
    }
    .main-paper::before { border-color: rgba(185,154,104,.60) !important; }
    .section, .section:nth-of-type(odd), .section:nth-of-type(even) {
        color: #594A3B !important;
        background: linear-gradient(145deg, rgba(255,253,248,.99), rgba(244,235,221,.97)) !important;
        border-color: rgba(185,154,104,.72) !important;
        box-shadow: 0 18px 48px rgba(91,71,48,.09),
                    inset 0 0 0 1px rgba(255,255,255,.82),
                    inset 0 0 42px rgba(185,154,104,.055) !important;
    }
    .section::before { border-color: rgba(185,154,104,.30) !important; }
    .section::after { color: rgba(185,154,104,.16) !important; }
    .section .section-title, .section .hero-names { color: #786247 !important; }
    .section .section-subtitle, .section .hero-description { color: #8A7967 !important; }
    .section .hero-kicker, .section .hero-flower, .hero-and,
    .small-flower { color: #B99A68 !important; }
    .section.hero {
        color: #594A3B !important;
        background: linear-gradient(145deg, #FFFDF8, #F0E5D3) !important;
        border-color: rgba(185,154,104,.78) !important;
    }
    .section.hero .section-title, .section.hero .hero-names { color: #786247 !important; }
    .section.hero .hero-description { color: #81705E !important; }
    .section.hero .hero-kicker, .section.hero .hero-flower { color: #B99A68 !important; }

    /* Countdown: editorial typography, luminous numerals and ornamental rhythm. */
    .countdown-heading {
        color: #786247 !important;
        font-size: clamp(32px, 6vw, 49px) !important;
        line-height: 1.8 !important;
        letter-spacing: .2px;
    }
    .countdown-intro {
        color: #8A7967 !important;
        font-size: clamp(15px, 2.4vw, 19px) !important;
        line-height: 2.25 !important;
    }
    .countdown-card {
        background:
            radial-gradient(ellipse at 50% 0%, #fff 0%, transparent 62%),
            linear-gradient(145deg, #FFFDF8, #EDE0CC) !important;
        border-color: rgba(185,154,104,.76) !important;
        box-shadow: 0 18px 42px rgba(91,71,48,.10), inset 0 1px 0 #fff !important;
    }
    .fog-wrap {
        background: linear-gradient(145deg, #F8F1E5, #E8DCC8) !important;
        border-color: rgba(185,154,104,.62) !important;
        touch-action: none !important;
    }
    .fog-wrap .count-unit {
        position: relative;
        overflow: hidden;
        background:
            radial-gradient(ellipse at 50% 0%, #fff 0%, transparent 68%),
            linear-gradient(150deg, #FFFEFA, #F0E5D3) !important;
        border: 1px solid rgba(185,154,104,.52) !important;
        box-shadow: inset 0 2px 0 #fff, 0 12px 24px rgba(91,71,48,.08) !important;
    }
    .fog-wrap .count-unit::before {
        content: "✧";
        position: absolute;
        top: 8px;
        right: 11px;
        color: rgba(185,154,104,.55);
        font-size: 15px;
    }
    .fog-wrap .count-number {
        font-family: "Cormorant Garamond", Georgia, serif !important;
        font-size: clamp(52px, 8vw, 76px) !important;
        font-weight: 600 !important;
        font-variant-numeric: lining-nums tabular-nums;
        line-height: 1.1 !important;
        letter-spacing: 1px;
        color: #786247 !important;
        text-shadow: 0 2px 0 rgba(255,255,255,.95), 0 7px 18px rgba(185,154,104,.18);
    }
    .fog-wrap .count-label {
        color: #A18458 !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        letter-spacing: .3px;
    }
    .fog-instruction {
        color: rgba(89,74,59,.82) !important;
        text-shadow: 0 1px 5px rgba(255,255,255,.95) !important;
    }
    #fog-canvas { border-radius: 18px !important; }

    /* Organic, hand-drawn gallery silhouettes instead of rigid rectangles. */
    .gallery-item {
        padding: 12px !important;
        border: 1px solid rgba(185,154,104,.78) !important;
        background: linear-gradient(145deg, #FFFDF8, #E8DCC8 58%, #D7C29F) !important;
        box-shadow: 0 18px 38px rgba(91,71,48,.13), inset 0 0 0 2px rgba(255,255,255,.78) !important;
        border-radius: 35px 52px 29px 47px / 42px 31px 55px 28px !important;
        overflow: visible !important;
        isolation: isolate;
    }
    .gallery-item::before {
        content: "";
        position: absolute;
        z-index: -1;
        inset: -5px;
        border: 1px solid rgba(185,154,104,.55);
        border-radius: 29px 48px 36px 55px / 32px 48px 27px 51px;
        transform: rotate(-.65deg);
        pointer-events: none;
    }
    .gallery-item:nth-child(2n) {
        border-radius: 52px 30px 48px 34px / 30px 52px 32px 48px !important;
        transform: rotate(.45deg);
    }
    .gallery-item:nth-child(2n)::before { transform: rotate(1deg); }
    .gallery-item:nth-child(3n) {
        border-radius: 28px 48px 35px 56px / 48px 29px 53px 32px !important;
        transform: rotate(-.35deg);
    }
    .gallery-item img {
        border: 1px solid rgba(185,154,104,.48) !important;
        border-radius: 29px 43px 24px 39px / 35px 25px 45px 23px !important;
        aspect-ratio: 4 / 3;
        object-fit: cover;
    }
    .gallery-item:nth-child(2n) img {
        border-radius: 43px 24px 40px 28px / 24px 42px 27px 39px !important;
    }
    .gallery-item:hover { transform: translateY(-7px) rotate(0deg) scale(1.012); }
    .gallery-caption { color: #786247 !important; }
    .gallery-item::after { color: #B99A68 !important; }

    .date-card, .countdown-card, .rsvp-form, .address-card, .video-frame {
        background: linear-gradient(145deg, #FFFDF8, #F0E5D3) !important;
        border-color: rgba(185,154,104,.72) !important;
        box-shadow: 0 14px 34px rgba(91,71,48,.09), inset 0 1px 0 #fff !important;
    }
    .date-card .weekday, .date-card .date-number { color: #786247 !important; }
    .date-card .month, .address-icon { color: #B99A68 !important; }
    .address-text, .form-group label { color: #786247 !important; }
    .gold-button, .rsvp-submit {
        color: #594632 !important;
        border-color: #B99A68 !important;
        background: linear-gradient(125deg, #F3E7D1, #D6BF96 58%, #F7EEDC) !important;
        box-shadow: 0 9px 22px rgba(91,71,48,.13), inset 0 1px 0 #fff !important;
    }
    .form-control {
        color: #594A3B !important;
        background: rgba(255,253,248,.96) !important;
        border-color: rgba(185,154,104,.55) !important;
    }
    .footer {
        color: #786247 !important;
        background: linear-gradient(145deg, #FFFDF8, #EDE0CC) !important;
        border-color: rgba(185,154,104,.72) !important;
        box-shadow: 0 18px 42px rgba(91,71,48,.09), inset 0 0 0 6px rgba(185,154,104,.07) !important;
    }
    .footer .nastaliq { color: #786247 !important; }
    .footer-heart { color: #B99A68 !important; }
    #lightbox { background: rgba(73,59,43,.93) !important; }
    #lightbox-image { border-color: #C6A875 !important; }

    @keyframes waxImpact {
        0% { transform: scale(1) rotate(0); filter: brightness(1); }
        18% { transform: scale(1.12) rotate(-5deg); }
        36% { transform: scale(.94) rotate(4deg); }
        52% { transform: scale(1.06) rotate(-2deg); filter: brightness(1.18); }
        70% { transform: scale(.98) rotate(2deg); }
        100% { transform: scale(1) rotate(0); filter: brightness(1); }
    }
    @keyframes waxShardOne { to { transform: translate(-34px,-45px) rotate(-42deg) scale(.7); opacity: 0; } }
    @keyframes waxShardTwo { to { transform: translate(39px,-37px) rotate(48deg) scale(.65); opacity: 0; } }
    @keyframes waxShardThree { to { transform: translate(-38px,39px) rotate(36deg) scale(.72); opacity: 0; } }
    @keyframes waxShardFour { to { transform: translate(37px,42px) rotate(-52deg) scale(.68); opacity: 0; } }

    @media (max-width: 600px) {
        .envelope-inner-border { inset: 18px !important; }
        .wax-seal { width: 132px !important; height: 132px !important; }
        .countdown-heading { font-size: 32px !important; }
        .fog-wrap .countdown-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        }
        .fog-wrap .count-number { font-size: clamp(54px, 15vw, 70px) !important; }
        .gallery-item { margin: 4px 3px 9px !important; }
    }


    /* Use the exact user-uploaded envelope artwork as the intro. */
    #envelope-screen {
        background: #F4EBDD !important;
    }
    #envelope-screen::before,
    #envelope-screen::after { z-index: 20; pointer-events:none; }
    .envelope {
        position:absolute !important;
        inset:0 !important;
        width:100% !important;
        height:100% !important;
        display:block !important;
        perspective:1600px !important;
        transform-style:preserve-3d;
        overflow:hidden;
    }
    .envelope-glow, .envelope-inner-border, .envelope-paper,
    .envelope-bottom, .envelope-left, .envelope-right, .envelope-flap,
    .envelope-center { display:none !important; }
    .envelope-photo-base {
        position:absolute;
        inset:0;
        z-index:1;
        background-color:#F4EBDD;
        background-image:url("/static/envelope.jpg");
        background-repeat:no-repeat;
        background-position:center center;
        background-size:contain;
        transition:opacity .55s ease 1.15s;
    }
    .envelope-flap-piece {
        position:absolute;
        inset:0;
        z-index:3;
        background-image:url("/static/envelope.jpg");
        background-repeat:no-repeat;
        background-position:center center;
        background-size:100% 100%;
        backface-visibility:hidden;
        transform-style:preserve-3d;
        transition:transform 1.45s cubic-bezier(.18,.72,.16,1);
        will-change:transform;
        pointer-events:none;
    }
    .flap-top {
        clip-path:polygon(0 0,100% 0,50% 50%);
        transform-origin:50% 0%;
        transition-delay:.08s;
    }
    .flap-bottom {
        clip-path:polygon(0 100%,100% 100%,50% 50%);
        transform-origin:50% 100%;
        transition-delay:.28s;
    }
    .flap-left {
        clip-path:polygon(0 0,50% 50%,0 100%);
        transform-origin:0% 50%;
        transition-delay:.18s;
    }
    .flap-right {
        clip-path:polygon(100% 0,100% 100%,50% 50%);
        transform-origin:100% 50%;
        transition-delay:.38s;
    }
    .envelope-seal-photo {
        position:absolute;
        z-index:5;
        left:50%;
        top:50%;
        width:min(43vw, 190px);
        aspect-ratio:1;
        transform:translate(-50%,-50%);
        border-radius:50%;
        background-image:url("/static/envelope.jpg");
        background-repeat:no-repeat;
        background-position:center center;
        background-size:100vw 100dvh;
        clip-path:circle(48% at 50% 50%);
        pointer-events:none;
        transition:opacity .35s ease, transform .55s ease;
    }
    .wax-seal {
        position:absolute !important;
        z-index:8 !important;
        left:50% !important;
        top:50% !important;
        width:min(43vw, 190px) !important;
        height:auto !important;
        aspect-ratio:1 !important;
        padding:0 !important;
        transform:translate(-50%,-50%) !important;
        border:0 !important;
        border-radius:50% !important;
        background:transparent !important;
        box-shadow:none !important;
        cursor:pointer;
        animation:none !important;
        clip-path:none !important;
    }
    .wax-seal::before, .wax-seal::after { display:none !important; }
    .wax-seal .wax-shard {
        width:48%;
        height:48%;
        background-image:url("/static/envelope.jpg");
        background-size:100vw 100dvh;
        background-repeat:no-repeat;
        opacity:0;
        border:1px solid rgba(185,154,104,.3);
        box-shadow:0 10px 20px rgba(90,70,45,.22);
    }
    .wax-seal .shard-one { top:0;left:0; }
    .wax-seal .shard-two { top:0;right:0; }
    .wax-seal .shard-three { bottom:0;left:0; }
    .wax-seal .shard-four { bottom:0;right:0; }
    .wax-seal.seal-breaking { animation:sealTap .62s ease-in-out both !important; }
    .wax-seal.seal-broken .wax-shard { opacity:1; }
    .wax-seal.seal-broken .shard-one { animation:sealPiece1 .9s ease-out forwards; }
    .wax-seal.seal-broken .shard-two { animation:sealPiece2 .9s ease-out forwards; }
    .wax-seal.seal-broken .shard-three { animation:sealPiece3 .9s ease-out forwards; }
    .wax-seal.seal-broken .shard-four { animation:sealPiece4 .9s ease-out forwards; }
    .photo-open-hint {
        position:absolute;
        z-index:9;
        top:calc(50% + min(25vw, 112px));
        left:0;right:0;
        margin:0;
        color:#786247 !important;
        font-size:clamp(11px,3vw,14px);
        text-align:center;
        text-shadow:0 1px 5px #fff;
        animation:hintPulse 2s infinite;
    }
    #envelope-screen.opening .flap-top { transform:rotateX(-165deg) translateY(-7%); }
    #envelope-screen.opening .flap-bottom { transform:rotateX(165deg) translateY(7%); }
    #envelope-screen.opening .flap-left { transform:rotateY(165deg) translateX(-7%); }
    #envelope-screen.opening .flap-right { transform:rotateY(-165deg) translateX(7%); }
    #envelope-screen.opening .envelope-photo-base { opacity:0; }
    #envelope-screen.opening .envelope-seal-photo { opacity:0; transform:translate(-50%,-50%) scale(.55); }
    #envelope-screen.opening .photo-open-hint { opacity:0; transition:opacity .25s ease; }
    #envelope-screen.opening { animation:envelopeDisappear .9s 1.55s forwards !important; }
    @keyframes sealTap {
        0%,100% { transform:translate(-50%,-50%) scale(1) rotate(0); }
        20% { transform:translate(-50%,-50%) scale(.92) rotate(-5deg); }
        45% { transform:translate(-50%,-50%) scale(1.08) rotate(4deg); }
        70% { transform:translate(-50%,-50%) scale(.96) rotate(-2deg); }
    }
    @keyframes sealPiece1 { to { transform:translate(-34px,-45px) rotate(-38deg) scale(.65);opacity:0; } }
    @keyframes sealPiece2 { to { transform:translate(38px,-40px) rotate(42deg) scale(.65);opacity:0; } }
    @keyframes sealPiece3 { to { transform:translate(-40px,38px) rotate(34deg) scale(.65);opacity:0; } }
    @keyframes sealPiece4 { to { transform:translate(42px,42px) rotate(-45deg) scale(.65);opacity:0; } }
    @media(max-width:600px) {
        .envelope-photo-base, .envelope-flap-piece {
            background-size:100% 100%;
        }
        .envelope-seal-photo, .wax-seal {
            width:min(43vw, 175px) !important;
        }
    }


    /* Final polish: crop the uploaded portrait artwork and animate its real folds. */
    #envelope-screen { overflow:hidden !important; background:#F4EBDD !important; }
    .envelope-photo-base, .envelope-flap-piece {
        background-size:100% 125% !important;
        background-position:center center !important;
    }
    .envelope-photo-base {
        inset:0 !important;
        background-color:#F4EBDD !important;
    }
    .envelope-flap-piece {
        inset:0 !important;
        transform-style:preserve-3d !important;
        backface-visibility:hidden !important;
        filter:drop-shadow(0 10px 12px rgba(89,68,42,.16));
        transition:transform 1.8s cubic-bezier(.18,.78,.18,1) !important;
    }
    .flap-top { clip-path:polygon(3% 4%,97% 4%,50% 50%) !important; transform-origin:50% 4% !important; }
    .flap-bottom { clip-path:polygon(3% 96%,97% 96%,50% 50%) !important; transform-origin:50% 96% !important; }
    .flap-left { clip-path:polygon(3% 4%,50% 50%,3% 96%) !important; transform-origin:3% 50% !important; }
    .flap-right { clip-path:polygon(97% 4%,97% 96%,50% 50%) !important; transform-origin:97% 50% !important; }
    .envelope-seal-photo {
        width:min(43vw,190px) !important;
        background-size:100vw 125dvh !important;
        background-position:center center !important;
        border-radius:50% !important;
        filter:drop-shadow(0 8px 12px rgba(89,68,42,.2));
        transition:opacity .42s ease, transform .65s cubic-bezier(.2,.8,.2,1) !important;
    }
    .wax-seal { background:transparent !important; box-shadow:none !important; }
    .wax-seal .wax-shard { display:none !important; }
    .envelope-seal-photo::after {
        content:"";
        position:absolute;
        inset:8%;
        border-radius:50%;
        opacity:0;
        background:
          linear-gradient(72deg,transparent 48.8%,rgba(113,88,54,.78) 49.5%,rgba(255,255,255,.9) 50.2%,transparent 51%) ,
          linear-gradient(143deg,transparent 48.8%,rgba(113,88,54,.7) 49.5%,rgba(255,255,255,.9) 50.2%,transparent 51%);
        transition:opacity .18s ease;
    }
    .wax-seal.seal-breaking { animation:sealTap .65s ease-in-out both !important; }
    .wax-seal.seal-breaking + .photo-open-hint { opacity:0; }
    #envelope-screen:has(.wax-seal.seal-breaking) .envelope-seal-photo::after { opacity:1; }
    #envelope-screen.opening .envelope-seal-photo {
        opacity:0 !important;
        transform:translate(-50%,-50%) scale(.35) rotate(18deg) !important;
    }
    #envelope-screen.opening .flap-top { transform:rotateX(-172deg) translateY(-9%) !important; }
    #envelope-screen.opening .flap-bottom { transform:rotateX(172deg) translateY(9%) !important; }
    #envelope-screen.opening .flap-left { transform:rotateY(172deg) translateX(-9%) !important; }
    #envelope-screen.opening .flap-right { transform:rotateY(-172deg) translateX(9%) !important; }
    @media(max-width:600px) {
        .envelope-photo-base, .envelope-flap-piece { background-size:100% 125% !important; }
        .envelope-seal-photo { background-size:100vw 125dvh !important; }
    }

    /* A bespoke ornamental countdown: pearl paper, champagne metal, dramatic numerals. */
    .countdown-scene {
        position:relative !important;
        overflow:hidden !important;
        padding:clamp(38px,7vw,76px) clamp(17px,5vw,58px) !important;
        background:
          radial-gradient(ellipse at 50% 0%,rgba(255,255,255,.98),transparent 58%),
          linear-gradient(145deg,#FFFDF8 0%,#F2E6D3 52%,#E7D7BD 100%) !important;
        border:1px solid rgba(183,149,96,.68) !important;
        box-shadow:0 24px 60px rgba(92,70,42,.12),inset 0 0 0 7px rgba(255,255,255,.58),inset 0 0 0 8px rgba(185,154,104,.2) !important;
    }
    .countdown-scene::before {
        content:"";
        position:absolute;
        inset:12px;
        border:1px solid rgba(185,154,104,.38);
        border-radius:46% 54% 49% 51% / 2% 2% 2% 2%;
        pointer-events:none;
    }
    .countdown-ornament {
        position:relative;
        z-index:1;
        color:#B99A68;
        font-size:clamp(24px,4vw,36px);
        letter-spacing:12px;
        text-align:center;
        text-shadow:0 2px 8px rgba(185,154,104,.22);
    }
    .countdown-eyebrow {
        margin:12px 0 0;
        color:#A88B60;
        font:600 10px/1.5 "Cormorant Garamond",Georgia,serif;
        letter-spacing:5px;
        text-align:center;
    }
    .countdown-heading {
        margin:8px auto 0 !important;
        color:#755B3C !important;
        font-size:clamp(34px,6.2vw,54px) !important;
        line-height:1.75 !important;
        text-shadow:0 2px 0 #fff,0 8px 20px rgba(165,132,82,.16);
    }
    .countdown-intro {
        color:#8B7659 !important;
        font-size:clamp(14px,2.4vw,18px) !important;
        line-height:2.1 !important;
        margin:0 auto 24px !important;
    }
    .countdown-card {
        position:relative;
        width:min(100%,900px) !important;
        margin:24px auto 0 !important;
        padding:clamp(15px,3vw,30px) !important;
        border:1px solid rgba(177,143,91,.76) !important;
        border-radius:38px 26px 42px 30px / 30px 42px 27px 39px !important;
        background:
          radial-gradient(ellipse at 50% 0%,#fff 0%,transparent 62%),
          linear-gradient(145deg,#FFFEFA,#EDE0CA) !important;
        box-shadow:0 18px 48px rgba(91,70,44,.13),inset 0 1px 0 #fff,inset 0 0 0 5px rgba(255,255,255,.45) !important;
    }
    .countdown-topline,.countdown-bottomline {
        display:flex;
        align-items:center;
        justify-content:center;
        gap:18px;
        color:#9C8056;
        font-size:12px;
        letter-spacing:1px;
        padding:3px 0 17px;
    }
    .countdown-topline i { font-style:normal;color:#C2A36D;font-size:17px; }
    .countdown-bottomline { padding:18px 0 2px; color:#8A7454; font-size:13px; }
    .countdown-bottomline span { color:#B99A68; }
    .fog-wrap {
        position:relative !important;
        min-height:0 !important;
        padding:clamp(15px,3vw,26px) !important;
        border:1px solid rgba(183,149,96,.65) !important;
        border-radius:28px 18px 32px 22px / 22px 32px 20px 30px !important;
        background:
          radial-gradient(ellipse at 50% 0%,rgba(255,255,255,.96),transparent 68%),
          linear-gradient(145deg,#F7EFDF,#E6D6BC) !important;
        box-shadow:inset 0 2px 0 rgba(255,255,255,.92),inset 0 0 28px rgba(174,142,93,.12) !important;
        touch-action:none !important;
    }
    .fog-wrap .countdown-grid {
        display:grid !important;
        grid-template-columns:repeat(4,minmax(0,1fr)) !important;
        gap:clamp(8px,2vw,17px) !important;
        min-height:185px !important;
        padding:0 0 15px !important;
    }
    .fog-wrap .count-unit {
        position:relative;
        min-width:0;
        min-height:164px;
        display:flex;
        flex-direction:column;
        align-items:center;
        justify-content:center;
        padding:18px 7px !important;
        border:1px solid rgba(183,149,96,.66) !important;
        border-radius:48% 52% 46% 54% / 18% 18% 16% 16% !important;
        background:
          radial-gradient(ellipse at 50% 8%,#fff 0%,transparent 54%),
          linear-gradient(160deg,#FFFDF8,#E9D9BE) !important;
        box-shadow:0 12px 25px rgba(98,73,43,.10),inset 0 2px 0 #fff,inset 0 -12px 22px rgba(182,148,94,.08) !important;
    }
    .fog-wrap .count-unit::before {
        content:"✧";
        position:absolute;
        top:8px;
        color:#B99A68;
        font-size:15px;
        opacity:.85;
    }
    .fog-wrap .count-number {
        color:#705638 !important;
        font-family:"Cormorant Garamond",Georgia,serif !important;
        font-size:clamp(48px,8vw,78px) !important;
        font-weight:600 !important;
        line-height:1 !important;
        letter-spacing:1px;
        font-variant-numeric:lining-nums tabular-nums;
        text-shadow:0 2px 0 #fff,0 8px 20px rgba(166,131,78,.2);
    }
    .fog-wrap .count-label {
        margin-top:12px !important;
        color:#9B7C50 !important;
        font-family:"Vazirmatn",Tahoma,sans-serif !important;
        font-size:13px !important;
        font-weight:600 !important;
    }
    .fog-instruction {
        color:#7E684A !important;
        font-size:11px !important;
        text-shadow:0 1px 5px rgba(255,255,255,.95);
    }
    #fog-canvas { border-radius:20px !important; }
    .gallery-item {
        position:relative !important;
        border:0 !important;
        padding:14px !important;
        background:transparent !important;
        box-shadow:none !important;
        border-radius:0 !important;
        overflow:visible !important;
    }
    .gallery-item::before {
        content:"";
        position:absolute;
        inset:2px;
        z-index:-1;
        border:2px solid rgba(183,149,96,.8);
        border-radius:41% 59% 52% 48% / 9% 12% 8% 10%;
        transform:rotate(-1.3deg);
        filter:drop-shadow(0 10px 13px rgba(91,70,44,.15));
        pointer-events:none;
    }
    .gallery-item::after {
        content:"✧";
        position:absolute;
        top:-1px;
        right:18px;
        color:#B99A68;
        font-size:22px;
        pointer-events:none;
    }
    .gallery-item img {
        width:100%;
        display:block;
        border:0 !important;
        border-radius:38% 62% 48% 52% / 8% 10% 7% 9% !important;
        object-fit:cover;
        box-shadow:0 12px 30px rgba(91,70,44,.13);
    }
    .gallery-item:nth-child(2n)::before { transform:rotate(1.1deg);border-radius:58% 42% 48% 52% / 10% 8% 11% 9%; }
    .gallery-item:nth-child(2n) img { border-radius:59% 41% 52% 48% / 9% 11% 8% 10% !important; }
    .gallery-item:nth-child(3n)::before { transform:rotate(-.7deg);border-radius:46% 54% 61% 39% / 8% 11% 9% 12%; }
    .gallery-item:nth-child(3n) img { border-radius:45% 55% 60% 40% / 11% 8% 12% 9% !important; }
    .gallery-caption { color:#806746 !important; }
    @media(max-width:600px) {
        .countdown-scene { padding:40px 14px !important; }
        .countdown-card { padding:12px !important; }
        .fog-wrap { padding:12px !important; }
        .fog-wrap .countdown-grid { grid-template-columns:repeat(2,minmax(0,1fr)) !important; gap:10px !important; }
        .fog-wrap .count-unit { min-height:132px !important; }
        .fog-wrap .count-number { font-size:clamp(53px,15vw,70px) !important; }
        .countdown-eyebrow { letter-spacing:3px; }
    }

    </style>
</head>

<body class="locked">

    <!-- =================================================
         پاکت دعوت‌نامه
    ================================================== -->

    <div id="envelope-screen">
        <div class="envelope-glow"></div>

        <div class="envelope">
            <div class="envelope-photo-base" aria-hidden="true"></div>
            <div class="envelope-flap-piece flap-top" aria-hidden="true"></div>
            <div class="envelope-flap-piece flap-bottom" aria-hidden="true"></div>
            <div class="envelope-flap-piece flap-left" aria-hidden="true"></div>
            <div class="envelope-flap-piece flap-right" aria-hidden="true"></div>
            <div class="envelope-seal-photo" aria-hidden="true"></div>
            <button
                class="wax-seal"
                id="open-envelope"
                type="button"
                aria-label="شکستن مهر و باز کردن دعوت‌نامه">
                <span class="wax-shard shard-one" aria-hidden="true"></span>
                <span class="wax-shard shard-two" aria-hidden="true"></span>
                <span class="wax-shard shard-three" aria-hidden="true"></span>
                <span class="wax-shard shard-four" aria-hidden="true"></span>
            </button>
            <div class="open-hint photo-open-hint">
                برای شکستن مهر و گشودن نامه لمس کنید
            </div>
        </div>
    </div>

    <!-- =================================================
         محتوای اصلی سایت
    ================================================== -->

    <main id="main-site">
        <div class="main-paper">
            <div class="content">

                <!-- معرفی -->
                <section class="section gold-frame hero reveal">
                    <span class="corner-decoration top-right"></span>
                    <span class="corner-decoration top-left"></span>
                    <span class="corner-decoration bottom-right"></span>
                    <span class="corner-decoration bottom-left"></span>

                    <div class="hero-kicker">
                        به نام عشق و آغاز یک زندگی
                    </div>

                    <h1 class="hero-names nastaliq">
                        {{ groom }}
                        <span class="hero-and">&</span>
                        {{ bride }}
                    </h1>

                    <img
                        class="ornament-divider"
                        src="/static/ornaments/floral-divider.png"
                        alt=""
                        onerror="this.style.display='none'">

                    <p class="hero-description">
                        با قلبی سرشار از شادی، آغاز فصل تازه‌ای از
                        زندگی‌مان را جشن می‌گیریم و حضور گرم شما را
                        در این لحظه زیبا و به‌یادماندنی گرامی می‌داریم.
                    </p>

                    <div class="hero-flower">❦ ✧ ❦</div>
                </section>

                <!-- تاریخ و ساعت -->
                <section class="section gold-frame reveal">
                    <h2 class="section-title nastaliq">
                        قرار عاشقانه ما
                    </h2>

                    <p class="section-subtitle">
                        روزی که دوست داریم در کنار شما به خاطره تبدیل شود
                    </p>

                    <div class="date-card">
                        <div class="weekday">چهارشنبه</div>
                        <div class="date-number">۲</div>
                        <div class="month">دی‌ماه ۱۴۰۵</div>
                        <div class="time">از ساعت ۱۹:۰۰ تا ۲۲:۰۰</div>
                    </div>
                </section>

                <!-- شمارش معکوس -->
                <section class="section gold-frame reveal countdown-scene">
                    <div class="countdown-ornament" aria-hidden="true">✧ ❦ ✧</div>
                    <div class="countdown-eyebrow">THE MOMENT WE MEET</div>
                    <h2 class="section-title nastaliq countdown-heading">
                        لحظه‌شماری برای دیدار
                    </h2>
                    <p class="section-subtitle countdown-intro">
                        تا شبی که خاطره‌اش برای همیشه در دل‌مان می‌ماند
                    </p>

                    <div class="countdown-card">
                        <div class="countdown-topline"><span>۲ دی ۱۴۰۵</span><i>✦</i><span>۱۹:۰۰</span></div>
                        <div class="fog-wrap" id="fog-wrap">
                            <div class="countdown-grid" id="countdown">
                                <div class="count-unit"><span class="count-number" id="days">۰۰</span><span class="count-label">روز</span></div>
                                <div class="count-unit"><span class="count-number" id="hours">۰۰</span><span class="count-label">ساعت</span></div>
                                <div class="count-unit"><span class="count-number" id="minutes">۰۰</span><span class="count-label">دقیقه</span></div>
                                <div class="count-unit"><span class="count-number" id="seconds">۰۰</span><span class="count-label">ثانیه</span></div>
                            </div>
                            <canvas id="fog-canvas"></canvas>
                            <div class="fog-instruction">با لمس و حرکت انگشت، مهِ زمان را کنار بزن</div>
                        </div>
                        <div class="countdown-bottomline"><span>✧</span> هر ثانیه، یک قدم نزدیک‌تر <span>✧</span></div>
                    </div>
                    <div class="countdown-ornament bottom-ornament" aria-hidden="true">❦</div>
                </section>

                <!-- گالری -->
                {% if photos %}
                <section class="section gold-frame reveal">
                    <h2 class="section-title nastaliq">
                        قاب‌هایی از خاطره
                    </h2>

                    <p class="section-subtitle">
                        لحظه‌هایی که دوست داریم با شما شریک شویم
                    </p>

                    <div class="gallery-grid">
                        {% for photo in photos %}
                        <div class="gallery-item"
                             onclick="openLightbox('{{ photo }}')">
                            <img src="{{ photo }}"
                                 alt="عکس خاطره"
                                 loading="lazy">
                            <div class="gallery-caption">
                                ✧ لحظه‌ای برای همیشه ✧
                            </div>
                        </div>
                        {% endfor %}
                    </div>
                </section>
                {% endif %}

                <!-- ویدئو -->
                {% if video_exists %}
                <section class="section gold-frame reveal">
                    <h2 class="section-title nastaliq">
                        لحظه‌های متحرک ما
                    </h2>

                    <p class="section-subtitle">
                        تماشای خاطره‌ها در قاب تصویر
                    </p>

                    <div class="video-frame">
                        <video controls playsinline preload="metadata">
                            <source src="/static/wedding.mp4" type="video/mp4">
                            مرورگر شما از پخش ویدئو پشتیبانی نمی‌کند.
                        </video>
                    </div>
                </section>
                {% endif %}

                <!-- آدرس -->
                <section class="section gold-frame reveal">
                    <h2 class="section-title nastaliq">
                        نشانی جشن ما
                    </h2>

                    <p class="section-subtitle">
                        خوشحال می‌شویم مسیر شادی‌مان را با ما همراه شوید
                    </p>

                    <div class="address-card">
                        <div class="address-icon">⌖</div>

                        <div class="address-text">
                            {{ address }}
                        </div>

                        <a class="gold-button"
                           href="{{ map_url }}"
                           target="_blank"
                           rel="noopener">
                            مشاهده مسیر روی نقشه
                            <span>✧</span>
                        </a>
                    </div>
                </section>

                <!-- پاسخ به دعوت‌نامه -->
                <section class="section gold-frame reveal">
                    <h2 class="section-title nastaliq">
                        پاسخ به دعوت‌نامه
                    </h2>

                    <p class="section-subtitle">
                        لطفاً حضور یا عدم حضورتان را به ما اطلاع دهید
                    </p>

                    {% if message %}
                    <div class="flash-message">
                        {{ message }}
                    </div>
                    {% endif %}

                    <form class="rsvp-form" method="POST" action="/">
                        <div class="form-group">
                            <label for="guest-name">نام و نام خانوادگی</label>
                            <input
                                class="form-control"
                                type="text"
                                id="guest-name"
                                name="name"
                                maxlength="80"
                                required
                                placeholder="نام شما">
                        </div>

                        <div class="form-group">
                            <label for="guest-count">تعداد نفرات</label>
                            <select
                                class="form-control"
                                id="guest-count"
                                name="count"
                                required>
                                <option value="1">۱ نفر</option>
                                <option value="2">۲ نفر</option>
                                <option value="3">۳ نفر</option>
                                <option value="4">۴ نفر</option>
                                <option value="5">۵ نفر</option>
                                <option value="6">۶ نفر</option>
                            </select>
                        </div>

                        <div class="form-group">
                            <label for="attendance">وضعیت حضور</label>
                            <select
                                class="form-control"
                                id="attendance"
                                name="attendance"
                                required>
                                <option value="حضور دارم">با افتخار می‌آیم</option>
                                <option value="متأسفانه نمی‌توانم بیایم">
                                    متأسفانه امکان حضور ندارم
                                </option>
                            </select>
                        </div>

                        <button class="rsvp-submit" type="submit">
                            ثبت پاسخ و ارسال
                            ✧
                        </button>
                    </form>
                </section>

                <!-- پایان -->
                <footer class="footer reveal">
                    <div class="small-flower">❦ ✧ ❦</div>

                    <div class="nastaliq"
                         style="font-size:30px;color:var(--wine)">
                        چشم‌انتظار دیدار شما هستیم
                    </div>

                    <div>
                        با مهر، {{ groom }} و {{ bride }}
                    </div>

                    <div class="footer-heart">♥</div>
                </footer>

            </div>
        </div>
    </main>

    <!-- نمایش بزرگ عکس -->
    <div id="lightbox" onclick="closeLightbox()">
        <button class="lightbox-close"
                type="button"
                aria-label="بستن"
                onclick="closeLightbox()">×</button>

        <img id="lightbox-image" src="" alt="نمایش عکس">
    </div>

    <!-- موسیقی -->
    {% if music_exists %}
    <audio id="background-music"
           src="/static/music.mp3"
           loop
           preload="auto"></audio>
    {% endif %}

    <script>
    /* =====================================================
       باز کردن پاکت
    ===================================================== */

    const envelopeScreen = document.getElementById("envelope-screen");
    const openEnvelopeButton = document.getElementById("open-envelope");
    const mainSite = document.getElementById("main-site");

    let envelopeOpened = false;

    function openEnvelope() {
        if (envelopeOpened) return;
        envelopeOpened = true;

        const seal = openEnvelopeButton;
        seal.classList.add("seal-breaking");

        const music = document.getElementById("background-music");
        if (music) {
            music.volume = 0.45;
            const playPromise = music.play();
            if (playPromise && typeof playPromise.catch === "function") {
                playPromise.catch(() => {});
            }
        }

        // اول مهر ترک می‌خورد و تکه‌های موم از هم جدا می‌شوند.
        window.setTimeout(() => {
            seal.classList.add("seal-broken");
            envelopeScreen.classList.add("opening");
        }, 620);

        // بعد از باز شدن چهار لَت، سایت نمایان می‌شود.
        window.setTimeout(() => {
            envelopeScreen.classList.add("hidden");
            mainSite.classList.add("visible");
            document.body.classList.remove("locked");
            startReveal();
        }, 2650);
    }

    openEnvelopeButton.addEventListener("click", openEnvelope);

    /* =====================================================
       شمارش معکوس
    ===================================================== */

    const weddingTime = new Date(
        {{ countdown_date | tojson }}
    ).getTime();

    const digits = value =>
        String(value).padStart(2, "0");

    function updateCountdown() {
        const now = Date.now();
        let difference = weddingTime - now;

        if (difference < 0) difference = 0;

        const days = Math.floor(difference / 86400000);
        const hours = Math.floor((difference % 86400000) / 3600000);
        const minutes = Math.floor((difference % 3600000) / 60000);
        const seconds = Math.floor((difference % 60000) / 1000);

        document.getElementById("days").textContent = digits(days);
        document.getElementById("hours").textContent = digits(hours);
        document.getElementById("minutes").textContent = digits(minutes);
        document.getElementById("seconds").textContent = digits(seconds);
    }

    updateCountdown();
    window.setInterval(updateCountdown, 1000);

    /* =====================================================
       مه تعاملی شمارش معکوس
       پوشش کاملاً مات؛ پاک شدن فقط زیر انگشت
    ===================================================== */

    const fogCanvas = document.getElementById("fog-canvas");
    const fogWrap = document.getElementById("fog-wrap");
    const fogContext = fogCanvas.getContext("2d", {
        alpha: true,
        desynchronized: true
    });

    let fogWidth = 0;
    let fogHeight = 0;
    let isErasingFog = false;
    let lastFogPoint = null;

    function drawFog() {
        if (!fogCanvas || !fogContext || !fogWrap) return;

        const rect = fogWrap.getBoundingClientRect();
        const dpr = Math.min(window.devicePixelRatio || 1, 2);

        fogWidth = rect.width;
        fogHeight = rect.height;

        fogCanvas.width = Math.max(1, Math.round(fogWidth * dpr));
        fogCanvas.height = Math.max(1, Math.round(fogHeight * dpr));

        fogCanvas.style.width = fogWidth + "px";
        fogCanvas.style.height = fogHeight + "px";

        fogContext.setTransform(dpr, 0, 0, dpr, 0, 0);
        fogContext.globalCompositeOperation = "source-over";

        // مه کاملاً مات است و متن از زیر آن دیده نمی‌شود.
        fogContext.fillStyle = "#e7d6ba";
        fogContext.fillRect(0, 0, fogWidth, fogHeight);

        // بافت ظریف روی مه
        const gradient = fogContext.createLinearGradient(
            0, 0, fogWidth, fogHeight
        );

        gradient.addColorStop(0, "rgba(255,250,238,0.22)");
        gradient.addColorStop(1, "rgba(184,138,66,0.12)");

        fogContext.fillStyle = gradient;
        fogContext.fillRect(0, 0, fogWidth, fogHeight);

        // لبه ظریف
        fogContext.strokeStyle = "rgba(184,138,66,0.28)";
        fogContext.lineWidth = 1;
        fogContext.strokeRect(0.5, 0.5, fogWidth - 1, fogHeight - 1);

        fogContext.globalCompositeOperation = "destination-out";
    }

    function eraseFogAt(x, y) {
        if (!fogContext) return;

        const radius = 22;

        fogContext.save();
        fogContext.globalCompositeOperation = "destination-out";

        const gradient = fogContext.createRadialGradient(
            x, y, 2,
            x, y, radius
        );

        gradient.addColorStop(0, "rgba(0,0,0,1)");
        gradient.addColorStop(0.72, "rgba(0,0,0,0.95)");
        gradient.addColorStop(1, "rgba(0,0,0,0)");

        fogContext.fillStyle = gradient;
        fogContext.beginPath();
        fogContext.arc(x, y, radius, 0, Math.PI * 2);
        fogContext.fill();

        if (lastFogPoint) {
            fogContext.lineCap = "round";
            fogContext.lineJoin = "round";
            fogContext.strokeStyle = "rgba(0,0,0,0.9)";
            fogContext.lineWidth = radius * 1.2;
            fogContext.beginPath();
            fogContext.moveTo(lastFogPoint.x, lastFogPoint.y);
            fogContext.lineTo(x, y);
            fogContext.stroke();
        }

        fogContext.restore();
        fogContext.globalCompositeOperation = "destination-out";

        lastFogPoint = { x, y };
    }

    function fogPointerDown(event) {
        if (event.pointerType === "mouse" && event.button !== 0) return;

        isErasingFog = true;
        lastFogPoint = null;

        const rect = fogCanvas.getBoundingClientRect();
        eraseFogAt(
            event.clientX - rect.left,
            event.clientY - rect.top
        );

        if (fogCanvas.setPointerCapture) {
            try {
                fogCanvas.setPointerCapture(event.pointerId);
            } catch (_) {}
        }
    }

    function fogPointerMove(event) {
        if (!isErasingFog) return;

        const rect = fogCanvas.getBoundingClientRect();
        eraseFogAt(
            event.clientX - rect.left,
            event.clientY - rect.top
        );
    }

    function fogPointerUp() {
        isErasingFog = false;
        lastFogPoint = null;
    }

    if (fogCanvas && fogContext) {
        drawFog();

        fogCanvas.addEventListener("pointerdown", fogPointerDown);
        fogCanvas.addEventListener("pointermove", fogPointerMove);
        fogCanvas.addEventListener("pointerup", fogPointerUp);
        fogCanvas.addEventListener("pointercancel", fogPointerUp);
        fogCanvas.addEventListener("lostpointercapture", fogPointerUp);

        let resizeTimer;

        window.addEventListener("resize", () => {
            window.clearTimeout(resizeTimer);
            resizeTimer = window.setTimeout(drawFog, 180);
        });
    }

    /* =====================================================
       نمایش مرحله‌ای بخش‌ها هنگام اسکرول
    ===================================================== */

    function startReveal() {
        const revealItems = document.querySelectorAll(".reveal");

        if (!("IntersectionObserver" in window)) {
            revealItems.forEach(item => item.classList.add("visible"));
            return;
        }

        const observer = new IntersectionObserver((entries, obs) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("visible");
                    obs.unobserve(entry.target);
                }
            });
        }, {
            threshold: 0.12,
            rootMargin: "0px 0px -35px 0px"
        });

        revealItems.forEach(item => observer.observe(item));
    }

    /* =====================================================
       گالری و نمایش بزرگ عکس
    ===================================================== */

    const lightbox = document.getElementById("lightbox");
    const lightboxImage = document.getElementById("lightbox-image");

    function openLightbox(src) {
        lightboxImage.src = src;
        lightbox.classList.add("show");
        document.body.style.overflow = "hidden";
    }

    function closeLightbox() {
        lightbox.classList.remove("show");
        document.body.style.overflow = "";
    }

    document.addEventListener("keydown", event => {
        if (event.key === "Escape") {
            closeLightbox();
        }
    });

    /* =====================================================
       ذرات درخشان محدود و سبک
    ===================================================== */

    function createSparkles() {
        if (window.matchMedia &&
            window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
            return;
        }

        const count = window.innerWidth < 600 ? 7 : 12;

        for (let i = 0; i < count; i++) {
            const sparkle = document.createElement("span");
            sparkle.className = "sparkle";

            sparkle.style.left = (Math.random() * 100) + "%";
            sparkle.style.top = (Math.random() * 100) + "%";
            sparkle.style.animationDelay = (Math.random() * 7) + "s";
            sparkle.style.animationDuration =
                (6 + Math.random() * 6) + "s";

            document.body.appendChild(sparkle);
        }
    }

    createSparkles();

    </script>
</body>
</html>
"""


# -------------------- مسیر اصلی سایت --------------------

@app.route("/", methods=["GET", "POST"])
def home():
    message = ""

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        count = request.form.get("count", "1").strip()
        attendance = request.form.get("attendance", "").strip()

        allowed_counts = {"1", "2", "3", "4", "5", "6"}
        allowed_attendance = {
            "حضور دارم",
            "متأسفانه نمی‌توانم بیایم",
        }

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

                telegram_message = (
                    "💌 پاسخ جدید دعوت‌نامه عروسی\n\n"
                    f"نام: {safe_name}\n"
                    f"تعداد نفرات: {count}\n"
                    f"وضعیت: {attendance}"
                )

                send_telegram_message(telegram_message)

                message = "پاسخ شما با موفقیت ثبت شد. از همراهی شما سپاسگزاریم."

            except Exception:
                app.logger.exception("Could not save RSVP")
                message = "ثبت پاسخ با مشکل روبه‌رو شد. لطفاً دوباره تلاش کنید."

    photos = existing_static_files(PHOTO_NAMES)

    return render_template_string(
        PAGE,
        groom=GROOM,
        bride=BRIDE,
        address=ADDRESS,
        map_url=MAP_URL,
        countdown_date=COUNTDOWN_DATE,
        photos=photos,
        video_exists=VIDEO_EXISTS,
        music_exists=MUSIC_EXISTS,
        message=message,
    )


# -------------------- اجرای محلی --------------------

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False,
    )