import { Viewer } from '@photo-sphere-viewer/core';
import { CubemapAdapter } from '@photo-sphere-viewer/cubemap-adapter';
import { PerspectiveCamera, Vector3 } from 'three';

const STORE = 'palace-sandbox-v1';
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

let scenes = [];
let sceneId = null;
let edit = false;
let brush = 'object';
let selected = null;
let viewer = null;
const SIGN = -1;

const ui = {
  scenes: $('#scenes'), markers: $('#markers'), status: $('#status'),
  note: $('#note'), mode: $('#mode'), file: $('#file'), overlay: $('#overlay'),
};

const scene = () => scenes.find((s) => s.id === sceneId);
const newId = () => Math.random().toString(36).slice(2, 9);
const norm = (d) => ((d + 180) % 360 + 360) % 360 - 180;
const status = (msg) => { ui.status.textContent = msg; };

/* ---------- persistence ---------- */
const save = () => localStorage.setItem(STORE, JSON.stringify(scenes));
const load = () => { const raw = localStorage.getItem(STORE); return raw ? JSON.parse(raw) : null; };

/* ---------- projection: sphere point -> screen ---------- */
const D = Math.PI / 180;
const pt = new Vector3();
const view = new Vector3();

function projectSigned(m, sign) {
  const cam = viewer.renderer.camera;
  const size = viewer.getSize();
  pt.setFromSphericalCoords(10, (90 - m.pitch) * D, sign * m.yaw * D);
  view.copy(pt).applyMatrix4(cam.matrixWorldInverse);
  const behind = view.z > -0.001;
  const p = pt.clone().project(cam);
  return { x: (p.x + 1) / 2 * size.width, y: (1 - p.y) / 2 * size.height, behind };
}

function project(m) { return projectSigned(m, SIGN); }

/* ---------- overlay rendering ---------- */
const spot = new Map();

function renderSpots() {
  const s = scene();
  if (!s || !viewer) return;
  const box = ui.overlay.getBoundingClientRect();
  const live = new Set();

  for (const m of s.markers) {
    live.add(m.id);
    let el = spot.get(m.id);
    if (!el) {
      el = document.createElement('div');
      el.className = 'spot';
      el.onclick = (e) => { e.stopPropagation(); onSpot(m.id); };
      ui.overlay.append(el);
      spot.set(m.id, el);
    }
    const sig = `${m.kind}|${m.label || ''}|${m.sprite || ''}`;
    if (el.dataset.sig !== sig) {
      el.dataset.sig = sig;
      el.dataset.kind = m.kind;
      el.innerHTML = m.kind === 'link'
        ? `<div class="door">\u2192</div><div class="cap">${esc(m.label || '')}</div>`
        : `<div class="obj">${m.sprite ? `<img src="${esc(m.sprite)}" alt="">` : esc((m.label || '?').slice(0, 2))}</div><div class="cap">${esc(m.label || '')}</div>`;
    }
    if (m.id === selected) el.classList.add('sel'); else el.classList.remove('sel');

    const p = project(m);
    const on = !p.behind && p.x > 8 && p.x < box.width - 8 && p.y > 8 && p.y < box.height - 8;
    el.style.display = on ? '' : 'none';
    if (on) el.style.transform = `translate(${p.x}px, ${p.y}px) translate(-50%, -50%)`;
  }
  for (const [id, el] of spot) {
    if (!live.has(id)) { el.remove(); spot.delete(id); }
  }
}

function onSpot(id) {
  const s = scene();
  const m = s.markers.find((x) => x.id === id);
  if (!m) return;
  if (!edit && m.kind === 'link' && m.to) { showScene(m.to); return; }
  select(id);
}

/* ---------- side lists ---------- */
function drawScenes() {
  ui.scenes.innerHTML = '';
  for (const s of scenes) {
    const li = document.createElement('li');
    li.textContent = s.name || s.id;
    if (s.id === sceneId) li.className = 'sel';
    li.onclick = () => showScene(s.id);
    ui.scenes.append(li);
  }
}

function drawList() {
  const s = scene();
  ui.markers.innerHTML = '';
  if (!s) return;
  for (const m of s.markers) {
    const li = document.createElement('li');
    li.textContent = `${m.kind === 'link' ? '\u2192' : '\u25cf'} ${m.label || m.note || m.id}`;
    if (selected === m.id) li.className = 'sel';
    li.onclick = () => select(m.id);
    ui.markers.append(li);
  }
}

function select(id) {
  selected = id;
  drawList();
  drawPanel();
}

function drawPanel() {
  const s = scene();
  const m = s && s.markers.find((x) => x.id === selected);
  if (!m) { ui.note.innerHTML = ''; return; }
  const linkOpts = scenes.filter((x) => x.id !== sceneId)
    .map((x) => `<option value="${x.id}" ${m.to === x.id ? 'selected' : ''}>${esc(x.name)}</option>`).join('');
  ui.note.innerHTML = `
    <label>Label</label><input id="f-label" value="${esc(m.label || '')}">
    <label>Note</label><textarea id="f-note" rows="3">${esc(m.note || '')}</textarea>
    ${m.kind === 'object' ? `<label>Sprite (png path)</label><input id="f-sprite" value="${esc(m.sprite || '')}">` : ''}
    ${m.kind === 'link' ? `<label>Door to</label><select id="f-to">${linkOpts}</select>` : ''}
    <div class="row" style="margin-top:8px">
      <button id="f-del">Delete</button>
      <button id="f-close">Deselect</button>
    </div>`;
  const upd = (patch) => { Object.assign(m, patch); save(); drawList(); };
  $('#f-label').oninput = (e) => upd({ label: e.target.value });
  $('#f-note').oninput = (e) => upd({ note: e.target.value });
  if ($('#f-sprite')) $('#f-sprite').oninput = (e) => upd({ sprite: e.target.value });
  if ($('#f-to')) $('#f-to').onchange = (e) => upd({ to: e.target.value });
  $('#f-del').onclick = () => removeMarker(m.id);
  $('#f-close').onclick = () => select(null);
}

function removeMarker(id) {
  scene().markers = scene().markers.filter((m) => m.id !== id);
  selected = null;
  save(); drawList(); drawPanel();
}

/* ---------- placing ---------- */
function place(yaw, pitch) {
  const s = scene();
  const m = { id: newId(), kind: brush, label: '', note: '', yaw: norm(yaw), pitch: norm(pitch) };
  if (brush === 'object') m.sprite = '';
  else m.to = (scenes.find((x) => x.id !== sceneId) || {}).id || '';
  s.markers.push(m);
  save(); drawList(); select(m.id);
  status(`placed ${m.kind} at yaw ${yaw.toFixed(1)} pitch ${pitch.toFixed(1)}`);
}

/* ---------- panorama ---------- */
// Bump when the images on disk change: the filenames stay the same, so without
// this the browser keeps the old faces.
const ASSET_V = 9;

// PSV's cubemap puts "front" behind the viewer, so the six faces are swapped
// front<->back and left<->right; that turns the room half a circle and leaves
// the marker yaws pointing at the things they name.
const SWAP = { front: "back", back: "front", left: "right", right: "left" };

async function cubeOf(s) {
  return Object.fromEntries(
    Object.entries(s.cube).map(([k, u]) => [
      SWAP[k] ?? k,
      `${u}?v=${ASSET_V}`,
    ]),
  );
}

const shapes = (c) => [c, [c.left, c.front, c.right, c.back, c.top, c.bottom]];

async function setPano(s) {
  let lastErr;
  const cube = await cubeOf(s);
  for (const shape of shapes(cube)) {
    try { await viewer.setPanorama(shape, { transition: false }); return true; }
    catch (e) { lastErr = e; }
  }
  status(`pano failed: ${lastErr && lastErr.message}`);
  return false;
}

async function showScene(id) {
  const s = scenes.find((x) => x.id === id);
  if (!s) return;
  sceneId = id;
  await setPano(s);
  drawScenes(); drawList(); drawPanel();
  status(`${s.name || id} \u00b7 ${s.markers.length} markers \u00b7 ${edit ? 'edit' : 'view'}`);
}

/* ---------- boot ---------- */
async function boot() {
  const local = load();
  if (local) { scenes = local; status('restored from local storage'); }
  else {
    scenes = await (await fetch('scenes.json', { cache: 'no-store' })).json();
    save();
    status('loaded scenes.json');
  }

  viewer = new Viewer({
    container: $('#viewer'),
    adapter: CubemapAdapter,
    navbar: false,
    mousewheel: true,
    touchmoveTwoFingers: true,
    defaultZoomLvl: 30,
  });

  viewer.addEventListener('click', (e) => {
    if (!edit) return;
    const d = e && e.data ? e.data : e;
    if (typeof d.yaw !== 'number' || typeof d.pitch !== 'number') return;
    place(d.yaw / D, d.pitch / D);   // click data is in radians
  });

  window.addEventListener('keydown', (e) => {
    if (e.target.matches('input, textarea, select')) return;
    if (e.key === 'e' || e.key === 'E') { toggleEdit(); return; }
    const m = scene() && scene().markers.find((x) => x.id === selected);
    if (!m) return;
    const step = e.shiftKey ? 5 : 1;
    const moves = { ArrowLeft: ['yaw', -step], ArrowRight: ['yaw', step], ArrowUp: ['pitch', step], ArrowDown: ['pitch', -step] };
    if (moves[e.key]) {
      e.preventDefault();
      m[moves[e.key][0]] = Math.max(-89, Math.min(89, m[moves[e.key][0]] + moves[e.key][1]));
      save(); drawList();
    }
    if (e.key === 'Delete' || e.key === 'Backspace') { e.preventDefault(); removeMarker(m.id); }
  });

  $('#mode').onclick = toggleEdit;
  $('#b-object').onclick = () => setBrush('object');
  $('#b-link').onclick = () => setBrush('link');
  $('#export').onclick = exportJson;
  $('#import').onclick = () => ui.file.click();
  $('#reset').onclick = async () => {
    if (!confirm('Discard local edits and reload scenes.json?')) return;
    localStorage.removeItem(STORE);
    scenes = await (await fetch('scenes.json', { cache: 'no-store' })).json();
    save(); await showScene(scenes[0].id);
  };
  ui.file.onchange = async () => {
    const f = ui.file.files[0];
    if (!f) return;
    scenes = JSON.parse(await f.text());
    save(); await showScene(scenes[0].id);
    ui.file.value = '';
  };

  await showScene(scenes[0].id);

  const loop = () => { renderSpots(); requestAnimationFrame(loop); };
  loop();

  window.__palace = { scenes, viewer, project: (m) => project(m), both: (m) => ({ plus: projectSigned(m, 1), minus: projectSigned(m, -1) }) };
  window.__ready = true;
}

function toggleEdit() {
  edit = !edit;
  $('#mode').textContent = edit ? 'Edit mode' : 'View mode';
  $('#mode').classList.toggle('on', edit);
  status(edit ? 'edit: click the pano to place' : 'view mode');
}

function setBrush(kind) {
  brush = kind;
  $('#b-object').classList.toggle('on', kind === 'object');
  $('#b-link').classList.toggle('on', kind === 'link');
}

function exportJson() {
  const blob = new Blob([JSON.stringify(scenes, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'scenes.json';
  a.click();
  URL.revokeObjectURL(a.href);
}

setBrush('object');
boot().catch((e) => status('boot failed: ' + e.message));
