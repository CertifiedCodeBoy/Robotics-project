/* Presenter player: one scene at a time, video full screen, cues timed to the video clock.
   Works before any render exists: a missing video falls back to a timed placeholder. */
(() => {
  const S = window.TALK;
  const stage = document.getElementById("stage");
  const vid = document.getElementById("vid");
  const ph = document.getElementById("placeholder");
  const layer = document.getElementById("overlays");
  const hud = document.getElementById("hud");
  const dots = document.getElementById("hud-dots");
  let i = 0, cues = [], fake = null, meter = null, paused = false, talkStart = performance.now();
  let pre = null, endedAt = null;   // pre-roll before the video; wall clock after a (trimmed) video ends

  S.forEach(() => dots.appendChild(document.createElement("i")));

  function now() {
    if (pre) return (performance.now() - pre.t0) / 1000 - pre.d;
    if (fake) return paused ? fake.at : fake.at + (performance.now() - fake.t0) / 1000;
    if (vid.ended && endedAt != null) return vid.duration + (performance.now() - endedAt) / 1000;
    return vid.currentTime;
  }

  function show(n) {
    i = Math.max(0, Math.min(S.length - 1, n));
    const sc = S[i];
    stage.dataset.field = sc.field || "neutral";
    stage.classList.toggle("text-back", !!sc.back);
    document.getElementById("hud-act").textContent = sc.act;
    document.getElementById("hud-title").textContent = `${i + 1}/${S.length} · ${sc.title}`;
    document.getElementById("hud-who").textContent = `Presenter ${sc.who}`;
    [...dots.children].forEach((d, k) => d.classList.toggle("on", k === i));
    layer.innerHTML = "";
    cues = sc.cues.map(([a, b, html, cls]) => {
      const el = document.createElement("div");
      el.className = `cue ${cls || ""}`;
      el.innerHTML = html;
      layer.appendChild(el);
      return { a, b, el };
    });
    meter = null;
    if (sc.meter) meter = window[sc.meter] || null;      // data/push.js, exported from Dap Push Draw.blend
    paused = false;
    fake = null;
    pre = null;
    ph.hidden = true;
    vid.hidden = false;
    if (!sc.video) return startFake(sc, "No video: HTML scene");
    endedAt = null;
    vid.src = `media/${sc.video}`;
    vid.currentTime = 0;
    if (sc.delay) { vid.pause(); pre = { t0: performance.now(), d: sc.delay }; }
    else { pre = null; vid.play().catch(() => {}); }
  }

  function startFake(sc, why) {
    vid.removeAttribute("src");
    vid.load();
    vid.hidden = true;
    fake = { t0: performance.now(), at: 0, dur: sc.frames / 24 };
    if (pre) { fake.t0 = pre.t0 + pre.d * 1000; pre = null; }
    stage.classList.remove("text-back");          // no picture yet: keep the text readable
    if (sc.video) {
      ph.hidden = false;
      document.getElementById("ph-name").textContent = sc.title;
      document.getElementById("ph-file").textContent = `media/${sc.video} · ${(sc.frames / 24).toFixed(1)} s`;
    }
  }

  vid.addEventListener("ended", () => { endedAt = performance.now(); });
  vid.addEventListener("error", () => { if (S[i].video && !fake) startFake(S[i]); });

  function tick() {
    if (pre && !paused && performance.now() - pre.t0 >= pre.d * 1000) { pre = null; vid.play().catch(() => {}); }
    let t = now();
    if (fake && t > fake.dur) { t = fake.dur; fake.at = t; fake.t0 = performance.now(); }
    for (const c of cues) c.el.classList.toggle("on", t >= c.a && (c.b == null || t < c.b));
    if (meter) {
      const k = Math.min(meter.balance.length - 1, Math.max(0, Math.round(t * meter.fps)));
      const needle = layer.querySelector(".needle");
      if (needle) needle.style.left = `${50 + 50 * meter.balance[k]}%`;
    }
    const s = Math.floor((performance.now() - talkStart) / 1000);
    document.getElementById("hud-clock").textContent =
      `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
    requestAnimationFrame(tick);
  }

  function togglePause() {
    paused = !paused;
    if (fake) { if (paused) { fake.at = now(); } else { fake.t0 = performance.now(); } return; }
    paused ? vid.pause() : vid.play();
  }

  document.addEventListener("keydown", (e) => {
    const k = e.key;
    if (["ArrowRight", "PageDown", "ArrowDown", "Enter"].includes(k)) show(i + 1);
    else if (["ArrowLeft", "PageUp", "ArrowUp"].includes(k)) show(i - 1);
    else if (k === " ") { e.preventDefault(); togglePause(); }
    else if (k === "r" || k === "R") show(i);
    else if (k === "f" || k === "F") document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
    else if (k === "h" || k === "H") hud.classList.toggle("hidden");
    else if (k === "t" || k === "T") talkStart = performance.now();
    else if (k === "?") document.getElementById("help").hidden ^= true;
    else if (/^[1-9]$/.test(k)) show(Number(k) - 1);
    else return;
  });
  stage.addEventListener("click", () => show(i + 1));

  const start = Number(new URLSearchParams(location.search).get("scene") || 1) - 1;
  show(start);
  requestAnimationFrame(tick);
})();
