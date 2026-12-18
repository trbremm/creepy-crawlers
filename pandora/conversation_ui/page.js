"use strict";
const $ = id => document.getElementById(id);
const draft = $("draft"), record = $("record"), log = $("history");
const icon = record.innerHTML;
let auth = "";
let prior = [], session = 0, asking = false, capture, playback;
function status(message) { $("status").textContent = message; }
function update() {
  $("send").disabled = !!capture || asking || !draft.value.trim();
  record.disabled = asking || !!capture && !capture.live;
  $("cancel").hidden = !capture;
  $("settings").disabled = !!capture;
  draft.style.height = "auto";
  draft.style.height = Math.min(150, draft.scrollHeight) + "px";
}
async function request(path, data) {
  const result = await fetch(path, {method:"POST", headers:{"Content-Type":"application/json", ...(auth ? {Authorization:auth} : {})},
    body:JSON.stringify(data)});
  if (!result.ok) throw Error((await result.json()).error || "Please reopen Pandora.");
  return path === "/say" ? result.blob() : result.json();
}
function stop() {
  if (!playback) return;
  playback.audio.pause();
  if (playback.url) URL.revokeObjectURL(playback.url);
  playback.button.textContent = "Listen to summary";
  playback = null;
}
async function listen(button, text) {
  if (capture) return;
  const same = playback?.button === button;
  stop();
  if (same) return;
  const item = playback = {button, audio:new Audio()};
  button.textContent = "Stop";
  status("");
  try {
    const blob = await request("/say", {text, voice:$("voice").value || null});
    if (item !== playback) return;
    item.audio.src = item.url = URL.createObjectURL(blob);
    item.audio.onended = () => { if (item === playback) stop(); };
    await item.audio.play();
  } catch (e) {
    if (item === playback) { stop(); status(e.message); }
  }
}
function add(parent, tag, text, cls="") {
  const node = document.createElement(tag);
  node.className = cls;
  node.textContent = text;
  parent.append(node);
  return node;
}
async function ask(text, typed=false) {
  if (asking || capture || !text) return;
  const id = session;
  stop();
  asking = true;
  update();
  status("Looking in the lab…");
  try {
    const result = await request("/ask", {text, prior});
    if (id !== session) return;
    if (typed && draft.value.trim() === text) draft.value = "";
    $("welcome").hidden = $("suggest").hidden = true;
    log.hidden = false;
    add(log, "article", text, "me");
    const reply = add(log, "article", "");
    add(reply, "strong", "Pandora");
    add(reply, "div", result.answer);
    prior = result.choices;
    prior.forEach((key,i) => {
      add(reply, "button", (i+1)+". "+key, "pick").onclick = () => ask(key);
    });
    const button = add(reply, "button", "Listen to summary", "listen");
    button.onclick = () => listen(button, result.spoken);
    status("");
    if ($("speak").ariaPressed === "true") button.click();
    reply.scrollIntoView({block:"start"});
  } catch (e) {
    if (id === session) status(e.message);
  } finally {
    if (id === session) { asking = false; update(); }
  }
}
function release(item) {
  clearTimeout(item.timer);
  item.live = false;
  item.stream?.getTracks().forEach(t => t.stop());
  if (item.ctx && item.ctx.state !== "closed") item.ctx.close();
}
function discard(message="") {
  if (capture) release(capture);
  capture = null;
  record.innerHTML = icon;
  record.classList.remove("busy");
  record.title = record.ariaLabel = "Record a message";
  status(message);
  update();
}
async function finish(item) {
  if (capture !== item || !item.live) return;
  release(item);
  update();
  if (item.length < 1600) return discard("Try a longer recording.");
  status("Transcribing locally…");
  const bytes = new Uint8Array(item.buffer.buffer, 0, 2*item.length);
  let raw = "";
  for (let i=0; i<bytes.length; i+=8192)
    raw += String.fromCharCode(...bytes.subarray(i,i+8192));
  try {
    const {text} = await request("/hear", {mode:item.mode, pcm:btoa(raw)});
    if (capture !== item) return;
    if (!text) return discard("No phrase recognized. Try again or type your question.");
    const combined = (draft.value+" "+text).trim();
    if (combined.length > draft.maxLength) return discard("Draft too long. Shorten it and try again.");
    draft.value = combined;
    discard("Review the text, then press Send.");
    draft.focus();
  } catch (e) { if (capture === item) discard(e.message); }
}
record.onclick = async () => {
  if (capture) return finish(capture);
  if (!navigator.mediaDevices?.getUserMedia || !window.isSecureContext) {
    status("This browser requires a trusted HTTPS connection for the microphone. Typing still works.");
    return;
  }
  stop();
  const item = capture = {mode:$("mode").value, buffer:new Int16Array(192000), length:0};
  status("Waiting for microphone access…");
  update();
  try {
    item.ctx = new AudioContext({sampleRate:16000});
    await item.ctx.resume();
    await item.ctx.audioWorklet.addModule("/mic.js");
    if (capture !== item) return;
    item.stream = await navigator.mediaDevices.getUserMedia({audio:true});
    if (capture !== item) return release(item);
    const node = new AudioWorkletNode(item.ctx, "recorder");
    node.port.onmessage = ({data}) => {
      if (!item.live) return;
      for (const sample of data) {
        item.buffer[item.length++] = Math.round(Math.max(-1,Math.min(1,sample))*32767);
        if (item.length === item.buffer.length) return finish(item);
      }
    };
    item.ctx.createMediaStreamSource(item.stream).connect(node).connect(item.ctx.destination);
    item.live = true;
    item.timer = setTimeout(() => finish(item), 12000);
    record.classList.add("busy");
    record.textContent = record.ariaLabel = record.title = "Finish";
    status("Listening for up to 12 seconds…");
    update();
  } catch (e) {
    if (capture === item) discard("Microphone unavailable. Check browser permissions or type instead.");
  }
};
$("cancel").onclick = () => discard();
$("compose").onsubmit = e => { e.preventDefault(); ask(draft.value.trim(), true); };
draft.oninput = update;
draft.onkeydown = e => {
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
    e.preventDefault();
    $("send").click();
  }
};
document.querySelectorAll("[data-q]").forEach(b => b.onclick = () => ask(b.dataset.q));
$("speak").onclick = function() {
  this.ariaPressed = String(this.ariaPressed !== "true");
  if (this.ariaPressed === "false") stop();
};
$("settings").onclick = () => $("options").showModal();
$("done").onclick = () => $("options").close();
$("mode").onchange = function() {
  $("hint").textContent = {
    guided:"Try hello, what can I do, how does Pandora work, tools, find fly, show the first one or show the second one.",
    dictate:"Use the English speech recognizer installed on this computer.",
    taught:"Match your private examples on this PC. Use TeachEar.cmd to teach a phrase first."
  }[this.value];
};
$("mode").onchange();
function reset() {
  session++;
  stop();
  prior = [];
  asking = false;
  log.replaceChildren();
  log.hidden = true;
  $("welcome").hidden = $("suggest").hidden = false;
  draft.value = "";
  discard();
}
$("clear").onclick = () => { reset(); draft.focus(); };
window.addEventListener("pagehide", reset);
document.addEventListener("keydown", e => {
  if (e.key === "Escape") { stop(); if (capture) discard(); }
});
reset();

if (location.protocol === "https:") {
  document.querySelector(".local").textContent = "Wi-Fi";
  document.querySelector("footer").lastChild.textContent = "Private Wi-Fi · Chat clears on reload";
  $("options").querySelector("p:last-of-type").textContent =
    "Tap the mic twice to start and finish. Audio goes to your PC for transcription. Review the text before sending.";
  $("mode").querySelector("[value=taught]").remove();
  $("pc").textContent = "http://127.0.0.1:" + (location.port || "443");
  $("pair").oncancel = event => event.preventDefault();
  $("pair").showModal();
  $("unlock").onsubmit = async event => {
    event.preventDefault();
    try {
      auth = (await request("/pair", {code:$("code").value})).auth;
      $("code").value = "";
      $("pair").close();
    } catch (e) { $("error").textContent = e.message; }
  };
}
