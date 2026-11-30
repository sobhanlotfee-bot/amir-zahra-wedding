(() => {
  "use strict";
  const intro = document.getElementById("intro");
  const openButton = document.getElementById("open-invitation");
  const page = document.getElementById("page");
  const music = document.getElementById("wedding-music");
  const musicButton = document.getElementById("music-toggle");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (intro && !reduceMotion) {
    for (let i = 0; i < 38; i++) {
      const dust = document.createElement("i");
      dust.className = "dust";
      dust.style.left = (Math.random() * 100) + "%";
      dust.style.top = (Math.random() * 100) + "%";
      dust.style.setProperty("--duration", (4 + Math.random() * 6) + "s");
      dust.style.animationDelay = (Math.random() * 6) + "s";
      intro.appendChild(dust);
    }
  }

  function releasePetals() {
    if (reduceMotion) return;
    for (let i = 0; i < 24; i++) {
      const petal = document.createElement("span");
      petal.className = "petal";
      petal.textContent = ["✦", "❀", "✧", "❁"][i % 4];
      petal.style.left = (Math.random() * 100) + "vw";
      petal.style.fontSize = (11 + Math.random() * 14) + "px";
      petal.style.setProperty("--fall", (6 + Math.random() * 6) + "s");
      petal.style.setProperty("--sway", ((Math.random() - .5) * 170) + "px");
      document.body.appendChild(petal);
      window.setTimeout(() => petal.remove(), 13000);
    }
  }

  let opened = false;
  if (openButton && intro && page) {
    openButton.addEventListener("click", async () => {
      if (opened) return;
      opened = true;
      intro.classList.add("is-opening");
      releasePetals();
      page.classList.add("visible");
      document.body.style.overflow = "auto";
      if (music) {
        try {
          music.volume = 0.42;
          await music.play();
          if (musicButton) musicButton.classList.add("is-playing");
        } catch (_) {
          // Browsers may block playback; the music button remains available.
        }
      }
      window.setTimeout(() => intro.classList.add("is-gone"), 1900);
      window.setTimeout(() => intro.remove(), 3000);
    });
  }

  if (music && musicButton) {
    musicButton.addEventListener("click", async () => {
      if (music.paused) {
        try {
          await music.play();
          musicButton.classList.add("is-playing");
          musicButton.textContent = "♫";
        } catch (_) {
          musicButton.textContent = "×";
        }
      } else {
        music.pause();
        musicButton.classList.remove("is-playing");
        musicButton.textContent = "▶";
      }
    });
  }

  const targetText = window.WEDDING_CONFIG && window.WEDDING_CONFIG.countdownDate;
  const countdown = document.getElementById("countdown");
  if (targetText && countdown) {
    const target = new Date(targetText).getTime();
    const labels = ["روز", "ساعت", "دقیقه", "ثانیه"];
    const renderCountdown = () => {
      const remaining = Math.max(0, target - Date.now());
      const values = [
        Math.floor(remaining / 86400000),
        Math.floor((remaining % 86400000) / 3600000),
        Math.floor((remaining % 3600000) / 60000),
        Math.floor((remaining % 60000) / 1000)
      ];
      countdown.innerHTML = values.map((value, index) =>
        '<div class="time-unit"><b>' + String(value).padStart(2, "0") +
        '</b><span>' + labels[index] + '</span></div>'
      ).join("");
    };
    renderCountdown();
    window.setInterval(renderCountdown, 1000);
  }

  // Soft reveal as each invitation chapter enters the viewport.
  if (!reduceMotion && "IntersectionObserver" in window) {
    const sections = document.querySelectorAll(".page .section-shell");
    sections.forEach((section, index) => {
      section.classList.add("reveal-ready");
      section.style.transitionDelay = (Math.min(index, 4) * 90) + "ms";
    });
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("reveal-in");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -35px 0px" });
    sections.forEach((section) => observer.observe(section));
  }

  // Delicate golden glimmers drift through the page.
  if (!reduceMotion) {
    let sparkleCount = 0;
    const sparkleTimer = window.setInterval(() => {
      if (document.visibilityState !== "visible" || sparkleCount >= 42) return;
      const sparkle = document.createElement("i");
      sparkle.className = "sparkle";
      sparkle.style.left = (8 + Math.random() * 84) + "vw";
      sparkle.style.top = (35 + Math.random() * 58) + "vh";
      sparkle.style.setProperty("--life", (2.2 + Math.random() * 2.2) + "s");
      document.body.appendChild(sparkle);
      sparkleCount++;
      window.setTimeout(() => { sparkle.remove(); sparkleCount--; }, 4700);
    }, 850);
    window.addEventListener("pagehide", () => window.clearInterval(sparkleTimer), { once: true });
  }


  // Automatically play the invitation like a short graphic film, then reveal the page.
  if (openButton && !reduceMotion) {
    window.setTimeout(() => {
      if (!opened && document.visibilityState === "visible") openButton.click();
    }, 10500);
  }


  // Keep the backdrop static and let the floating text sequence run before opening.
  if (intro && !reduceMotion) {
    document.body.style.overflow = "hidden";
  }

})();