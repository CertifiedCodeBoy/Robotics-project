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
  const previous = document.getElementById("previous");
  const playback = document.getElementById("playback");
  const next = document.getElementById("next");
  let pausedAt = 0;
  let i = 0, cues = [], fake = null, meter = null, paused = false, talkStart = performance.now();
  let pre = null, endedAt = null;   // pre-roll before the video; wall clock after a (trimmed) video ends

  S.forEach(() => dots.appendChild(document.createElement("i")));

  function now() {
    if (paused) return pausedAt;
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
    playback.textContent = "Pause";
    previous.disabled = i === 0;
    next.disabled = i === S.length - 1;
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
    if (!paused) {
      pausedAt = now();
      paused = true;
      vid.pause();
    } else {
      paused = false;
      const clock = performance.now();
      if (fake) { fake.at = pausedAt; fake.t0 = clock; }
      else if (pre) pre.t0 = clock - (pausedAt + pre.d) * 1000;
      else if (vid.ended) endedAt = clock - (pausedAt - vid.duration) * 1000;
      else vid.play().catch(() => {});
    }
    playback.textContent = paused ? "Play" : "Pause";
  }

  function stepFrame(direction) {
    if (!fake && !pre && !Number.isFinite(vid.duration)) return;
    if (!paused) togglePause();
    const end = fake ? fake.dur : vid.duration;
    const last = Number.isFinite(end) ? Math.ceil(end * 24) - 1 : 0;
    const current = Math.min(last + 1, Math.floor(pausedAt * 24 + 0.00001));
    const first = -Math.round((S[i].delay || 0) * 24);
    const frame = Math.min(last, Math.max(first, current + direction));
    pausedAt = frame / 24;
    if (fake) return;
    pre = frame < 0 ? { d: S[i].delay, t0: performance.now() } : null;
    endedAt = null;
    vid.currentTime = Math.max(0, pausedAt);
  }

  previous.addEventListener("click", () => show(i - 1));
  next.addEventListener("click", () => show(i + 1));
  playback.addEventListener("click", togglePause);

  document.addEventListener("keydown", (e) => {
    const k = e.key;
    if (e.target.closest("button") && (k === "Enter" || k === " ")) return;
    if (["ArrowLeft", "ArrowDown", "ArrowRight", "ArrowUp"].includes(k)) {
      e.preventDefault();
      stepFrame(k === "ArrowLeft" || k === "ArrowDown" ? -1 : 1);
    }
    else if (["PageDown", "Enter"].includes(k)) show(i + 1);
    else if (k === "PageUp") show(i - 1);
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
