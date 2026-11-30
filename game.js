// 罐罐通行稅・互動版 — branching story player. Data: story.json (built by ../build.py).
"use strict";
(async function () {
  const $ = (id) => document.getElementById(id);
  const cv = $("cv"), ctx = cv.getContext("2d");
  const voice = $("voice");
  const KEY = "houtong-endings-v1";
  const FPS = 12, WALK_TIME = 2.1, STOP_TIME = 0.3, STRAY_SPEED = 280;

  const S = await (await fetch("story.json")).json();
  const [W, H] = S.size;

  // ---------- images
  const img = {};
  const load = (src) => new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = src; });
  await Promise.all([
    ...Object.entries(S.bgs).map(async ([k, s]) => (img["bg:" + k] = await load(s))),
    ...Object.entries(S.chars).flatMap(([cid, c]) => Object.entries(c.cels).map(async ([n, s]) => (img[cid + ":" + n] = await load(s)))),
  ]);
  $("loading").remove();

  // ---------- state
  const st = {
    node: null, nid: null, i: -1, phase: "title",          // title | walk | line | choice | ending | gallery
    bg: "bridge", bgPrev: null, bgFade: 1,
    nodeStart: 0, lineStart: 0, lineDone: true,
    speaker: null, faces: {}, tourist: false, stray: false, strayStart: 0,
    lastChoice: "start", auto: false, muted: false, autoTimer: 0,
  };
  const blinks = {};
  const now = () => performance.now() / 1000;

  // ---------- endings memory
  const got = () => { try { return new Set(JSON.parse(localStorage.getItem(KEY) || "[]").map(String)); } catch { return new Set(); } };
  const save = (s) => localStorage.setItem(KEY, JSON.stringify([...s]));
  const nEnd = Object.keys(S.endings).length;
  function refreshCount() { const n = got().size; $("count").textContent = `${n}/${nEnd}`; $("count2").textContent = `${n}/${nEnd}`; }

  // ---------- drawing
  function cel(cid, name) { return img[cid + ":" + name] || null; }

  function mouthNow(cid) {
    if (st.phase !== "line" || cid !== st.speaker || st.lineDone) return "closed";
    const ln = st.node.lines[st.i], t = lineTime();
    let m = "closed";
    for (const [ct, shape] of ln.cues) { if (ct <= t) m = shape; else break; }
    return m;
  }

  function faceCel(cid, t) {
    const C = S.chars[cid];
    const faceName = st.faces[cid] || "default";
    const face = C.faces[faceName] || C.faces.default || {};
    let m = mouthNow(cid);
    if (!face[m]) m = m === "half" ? (face.open ? "open" : "closed") : "closed";
    const b = blinks[cid];
    if (b && m === "closed" && t >= b.at && t < b.at + 2 / FPS && face.blink) return face.blink;
    if (b && t >= b.at + 2 / FPS) b.at = t + 2.8 + Math.random() * 2.2;
    return face[m] || (C.faces.default || {}).closed;
  }

  function drawChar(cid, t, dx = 0, name = null, breath = true) {
    const C = S.chars[cid];
    const im = cel(cid, name || faceCel(cid, t));
    if (!im) return;
    const br = C.breath || {};
    const by = breath && br.amp ? Math.sin((2 * Math.PI * t) / (br.period || 3) + (br.phase || 0)) * br.amp : 0;
    const x = C.x + dx, y = C.y + by;
    if (C.clip_y) {
      ctx.save(); ctx.beginPath(); ctx.rect(0, 0, W, C.clip_y); ctx.clip();
      ctx.drawImage(im, x, y); ctx.restore();
    } else ctx.drawImage(im, x, y);
  }

  function drawBg(t) {
    const cur = img["bg:" + st.bg];
    if (st.bgPrev && st.bgFade < 1) {
      ctx.drawImage(img["bg:" + st.bgPrev], 0, 0, W, H);
      ctx.globalAlpha = st.bgFade; ctx.drawImage(cur, 0, 0, W, H); ctx.globalAlpha = 1;
      st.bgFade = Math.min(1, st.bgFade + 1 / 36);
    } else ctx.drawImage(cur, 0, 0, W, H);
  }

  function frame() {
    const t = now();
    drawBg(t);
    const order = Object.keys(S.chars).sort((a, b) => S.chars[a].z - S.chars[b].z);
    for (const cid of order) {
      if (cid === "stray") {
        if (!st.stray) continue;
        const C = S.chars.stray, el = t - st.strayStart;
        const dx = -2520 + el * STRAY_SPEED;
        if (C.x + dx > W + 50) { st.stray = false; continue; }
        const fr = C.walk[Math.floor(el * FPS / 2) % C.walk.length];
        drawChar("stray", t, dx, fr, false);
        continue;
      }
      if (cid === "tourist") {
        if (!st.tourist) continue;
        const el = t - st.nodeStart;
        if (st.phase === "walk" && el < WALK_TIME) {
          const C = S.chars.tourist, k = el / WALK_TIME;
          const fr = C.walk[Math.floor(el * FPS / 3) % C.walk.length];
          drawChar("tourist", t, -1000 * (1 - k), fr, false);
          continue;
        }
      }
      drawChar(cid, t);
    }
    tick(t);
    requestAnimationFrame(frame);
  }

  // ---------- story flow
  const lineTime = () => (st.muted ? now() - st.lineStart : voice.currentTime);

  function show(id, on) { $(id).hidden = !on; }

  function tick(t) {
    if (st.phase === "walk" && t - st.nodeStart >= WALK_TIME + STOP_TIME) { st.phase = "line"; playLine(0); }
    if (st.phase === "line" && !st.lineDone) {
      const ln = st.node.lines[st.i];
      if ((st.muted && now() - st.lineStart >= ln.dur) || (!st.muted && voice.ended)) finishLine();
    }
  }

  function setBg(k) {
    if (k === st.bg) return;
    st.bgPrev = st.bg; st.bg = k; st.bgFade = 0;
    if (k !== "bridge") st.stray = false;
  }

  function enter(nid) {
    const n = S.nodes[nid];
    st.nid = nid; st.node = n; st.i = -1; st.faces = {}; st.nodeStart = now();
    if (n.choices) st.lastChoice = nid;
    setBg(n.bg || "bridge");
    show("choices", false); show("ending", false); show("title", false); show("gallery", false);
    show("hud", true);
    if (n.stray) { st.stray = true; st.strayStart = now(); }
    if (n.walk_in) { st.tourist = true; st.phase = "walk"; show("dialog", false); return; }
    st.tourist = true; st.phase = "line"; playLine(0);
  }

  function playLine(i) {
    const ln = st.node.lines[i];
    st.i = i; st.speaker = ln.char; st.lineDone = false; st.lineStart = now();
    if (ln.bg) setBg(ln.bg);
    st.faces[ln.char] = ln.face || "default";
    const C = S.chars[ln.char];
    $("speaker").textContent = C.name; $("speaker").style.color = C.color;
    $("line").textContent = ln.text;
    $("dialog").classList.remove("done"); show("dialog", true);
    clearTimeout(st.autoTimer);
    voice.pause(); voice.src = ln.audio; voice.currentTime = 0;
    if (!st.muted) voice.play().catch(() => { st.muted = true; syncMute(); st.lineStart = now(); });
  }

  function finishLine() {
    st.lineDone = true; voice.pause();
    $("dialog").classList.add("done");
    if (st.auto) st.autoTimer = setTimeout(advance, 700);
  }

  function advance() {
    if (st.phase !== "line") return;
    if (!st.lineDone) { finishLine(); return; }
    if (st.i + 1 < st.node.lines.length) { playLine(st.i + 1); return; }
    const n = st.node;
    if (n.choices) return showChoices(n);
    if (n.ending) return showEnding(n.ending);
  }

  function showChoices(n) {
    st.phase = "choice"; clearTimeout(st.autoTimer);
    $("prompt").textContent = n.prompt || "";
    const box = $("choice-list"); box.innerHTML = "";
    n.choices.forEach(([label, to], k) => {
      const b = document.createElement("button");
      b.className = "choice"; b.innerHTML = `<b>${"ABC"[k]}</b>`; b.append(label);
      b.onclick = (e) => { e.stopPropagation(); enter(to); };
      box.append(b);
    });
    show("choices", true);
    box.firstChild.focus({ preventScroll: true });
  }

  function showEnding(k) {
    k = String(k); st.phase = "ending"; clearTimeout(st.autoTimer);
    const e = S.endings[k], g = got(), fresh = !g.has(k);
    g.add(k); save(g); refreshCount();
    $("end-kind").textContent = `結局 ${k}・${e.kind}` + (fresh ? "・NEW!" : "");
    $("end-icon").textContent = e.icon; $("end-title").textContent = e.title; $("end-text").textContent = e.text;
    $("end-count").textContent = g.size === nEnd ? `🎉 全部 ${nEnd} 個結局都收集到了！` : `已收集 ${g.size}/${nEnd} 個結局`;
    setTimeout(() => { show("dialog", false); show("ending", true); $("btn-retry").focus({ preventScroll: true }); }, 500);
  }

  function showGallery() {
    st.phase = "gallery"; voice.pause();
    const g = got(), ol = $("gallery-list"); ol.innerHTML = "";
    for (const [k, e] of Object.entries(S.endings)) {
      const li = document.createElement("li"), has = g.has(k);
      li.className = has ? "" : "locked";
      li.innerHTML = has ? `<span class="ic">${e.icon}</span><b></b><small></small>` : `<span class="ic">🔒</span><b>？？？</b><small>結局 ${k}</small>`;
      if (has) { li.querySelector("b").textContent = e.title; li.querySelector("small").textContent = `結局 ${k}・${e.kind}`; }
      ol.append(li);
    }
    refreshCount();
    show("ending", false); show("title", false); show("dialog", false); show("choices", false); show("gallery", true);
  }

  function toTitle() {
    st.phase = "title"; voice.pause(); clearTimeout(st.autoTimer);
    st.tourist = true; st.stray = false; st.faces = {}; setBg("bridge"); st.bgFade = 1;
    refreshCount();
    ["dialog", "choices", "ending", "gallery", "hud"].forEach((id) => show(id, false));
    show("title", true);
  }

  function syncMute() {
    $("btn-mute").textContent = st.muted ? "🔇" : "🔊";
    $("btn-mute").setAttribute("aria-pressed", String(st.muted));
  }

  // ---------- input
  $("btn-start").onclick = () => {
    voice.muted = false; voice.src = S.nodes.start.lines[0].audio; voice.play().then(() => voice.pause()).catch(() => {});
    enter("start");
  };
  $("btn-gallery").onclick = showGallery;
  $("btn-gallery2").onclick = showGallery;
  $("btn-back").onclick = toTitle;
  $("btn-again").onclick = () => enter("start");
  $("btn-retry").onclick = () => enter(st.lastChoice);
  $("btn-home").onclick = (e) => { e.stopPropagation(); toTitle(); };
  $("btn-reset").onclick = () => { if (confirm("確定要清除所有結局紀錄嗎？")) { save(new Set()); showGallery(); } };
  $("btn-auto").onclick = (e) => {
    e.stopPropagation(); st.auto = !st.auto; $("btn-auto").setAttribute("aria-pressed", String(st.auto));
    if (st.auto && st.phase === "line" && st.lineDone) advance();
  };
  $("btn-mute").onclick = (e) => {
    e.stopPropagation(); st.muted = !st.muted; syncMute();
    if (st.phase === "line" && !st.lineDone) {
      if (st.muted) { st.lineStart = now() - voice.currentTime; voice.pause(); }
      else { voice.currentTime = Math.min(now() - st.lineStart, st.node.lines[st.i].dur); voice.play().catch(() => {}); }
    }
  };
  $("stage").addEventListener("click", (e) => { if (e.target === cv || e.target.closest("#dialog")) advance(); });
  document.addEventListener("keydown", (e) => {
    if (e.key === " " || e.key === "Enter") {
      if (st.phase === "line") { e.preventDefault(); advance(); }
    } else if (st.phase === "choice" && /^[1-3]$/.test(e.key)) {
      const b = $("choice-list").children[+e.key - 1]; if (b) b.click();
    }
  });

  for (const cid of Object.keys(S.chars)) blinks[cid] = { at: now() + 1 + Math.random() * 2 };
  st.tourist = true;
  refreshCount(); syncMute();
  requestAnimationFrame(frame);

  // test hook for automated checks
  window.__game = { state: () => ({ phase: st.phase, node: st.nid, line: st.i, bg: st.bg }), enter, advance, endings: () => [...got()] };
})();
