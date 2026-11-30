/* Small cinematic effects; audio still starts only after the visitor taps the invitation. */
(() => {
  const cover = document.getElementById("cover");
  if (!cover || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const glow = document.createElement("div");
  glow.className = "cinema-glow";
  cover.prepend(glow);
  const stars = document.createElement("div");
  stars.className = "cinema-stars";
  for (let i = 0; i < 34; i++) {
    const star = document.createElement("i");
    star.className = "cinema-star";
    star.style.left = (Math.random() * 100) + "%";
    star.style.top = (Math.random() * 100) + "%";
    star.style.setProperty("--delay", (Math.random() * 6) + "s");
    star.style.setProperty("--duration", (4 + Math.random() * 5) + "s");
    stars.appendChild(star);
  }
  cover.appendChild(stars);
  const button = document.getElementById("open-card");
  if (button) button.addEventListener("click", () => {
    cover.classList.add("is-opening");
    for (let i = 0; i < 22; i++) {
      const petal = document.createElement("span");
      petal.className = "cinema-petal";
      petal.textContent = ["✦", "❀", "✧", "❁"][i % 4];
      petal.style.left = (Math.random() * 100) + "vw";
      petal.style.setProperty("--fall", (5 + Math.random() * 5) + "s");
      petal.style.setProperty("--sway", ((Math.random() - .5) * 180) + "px");
      petal.style.fontSize = (12 + Math.random() * 15) + "px";
      document.body.appendChild(petal);
      setTimeout(() => petal.remove(), 11000);
    }
  }, { once: true });
})();
