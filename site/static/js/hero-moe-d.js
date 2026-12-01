((global) => {
'use strict';
const R45 = Math.PI / 4;
const LOOKS = {
d: { title: 'D · изометрия + шины, мох + золото',
rot: R45, q: 0.52, n: 7, fill: 0.88, hw: 0.385, ip: 0.06, ig: 0.05,
bodyZ: 0.05, tileZ: 0.15, zk: 0.88, slabZ: 0.05, pad: 0.30, sides: 1, veins: 0.08, bus: 3,
mode: 'ripple', period: 2.05, period2: 3.1, life: 3.4, rise: 0.6, maxHot: 6,
acc: ['#7c9a58', '#d5ac4d'], accK: 0.84, glow: 0.05, grain: 0.018,
line: { w: 0.07, grow: 0.28, fade: 0.9, dot: 0.055, n: 4, len: 1.5 } },
};;
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;
const sm = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
const hash = (n) => {
let x = Math.imul(n ^ 0x9e3779b9, 0x85ebca6b);
x ^= x >>> 13; x = Math.imul(x, 0xc2b2ae35); x ^= x >>> 16;
return (x >>> 0) / 4294967296;
};
const rgbOf = (h) => {
h = String(h).trim();
if (h.indexOf('rgb') === 0) return h.match(/[\d.]+/g).slice(0, 3).map(Number);
const s = h.slice(1);
const n = parseInt(s.length === 3 ? s.replace(/./g, (c) => c + c) : s, 16);
return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};
const mix = (A, B, t) => [lerp(A[0], B[0], t), lerp(A[1], B[1], t), lerp(A[2], B[2], t)];
const col = (c, a) => (a == null
? 'rgb(' + (c[0] | 0) + ',' + (c[1] | 0) + ',' + (c[2] | 0) + ')'
: 'rgba(' + (c[0] | 0) + ',' + (c[1] | 0) + ',' + (c[2] | 0) + ',' + a + ')');
const FALLBACK = { dark: ['#171614', '#e8e4dc'], light: ['#fdfdfd', '#111111'] };
function palette(V, want, root) {
const st = getComputedStyle(root || document.documentElement);
let bg = st.getPropertyValue('--bg').trim(), ink = st.getPropertyValue('--ink').trim();
let dark;
if (want === 'dark' || want === 'light') dark = want === 'dark';
else {
const b = bg ? rgbOf(bg) : rgbOf(FALLBACK.dark[0]);
dark = b[0] * 0.299 + b[1] * 0.587 + b[2] * 0.114 < 128;
}
const fb = FALLBACK[dark ? 'dark' : 'light'];
if (want === 'dark' || want === 'light' || !bg || !ink) { bg = fb[0]; ink = fb[1]; }
const B = rgbOf(bg), I = rgbOf(ink);
const tone = (k) => mix(B, I, k);
const face = (c, k) => (dark ? mix(c, [7, 7, 9], k) : mix(c, I, k * 0.5));
const plateT = tone(dark ? 0.042 : 0.006);
const bodyT = tone(dark ? 0.075 : 0.035);
const sub = [tone(dark ? 0.205 : 0.105), tone(dark ? 0.105 : 0.062)];
return {
dark, ink: I, face,
plate: col(plateT), plateL: col(face(plateT, 0.55)), plateR: col(face(plateT, 0.36)),
plateEdge: col(I, dark ? 0.22 : 0.34),
body: col(bodyT), bodyL: col(face(bodyT, 0.5)), bodyR: col(face(bodyT, 0.3)),
bodyEdge: col(I, dark ? 0.16 : 0.32),
sub, subS: [col(sub[0]), col(sub[1])],
vein: col(I, dark ? V.veins * 0.65 : V.veins * 1.1),
shadow: dark ? 'rgba(0,0,0,.55)' : col(I, 0.13),
pin: col(I, dark ? 0.34 : 0.36),
acc: V.acc.map(rgbOf),
glow: V.acc.map((h2) => (dark ? rgbOf(h2) : mix(rgbOf(h2), I, 0.45))),
line: V.acc.map((h2) => (dark ? mix(rgbOf(h2), I, 0.06) : mix(rgbOf(h2), I, 0.22))),
bus: col(I, dark ? 0.34 : 0.52),
hair: dark ? 0.34 : 0.26,
};
}
function initHeroMoe(canvas, opts) {
opts = opts || {};
let V = LOOKS[opts.variant || canvas.dataset.heroMoe || 'a'] || LOOKS.a;
if (opts.grid) V = Object.assign({}, V, { n: opts.grid });
const g0 = canvas.getContext('2d', { alpha: true });
const dprCap = opts.dprCap || 2;
const dpr = () => Math.min(global.devicePixelRatio || 1, dprCap);
let K = palette(V, opts.theme || 'auto', canvas);
let S = null, cold = null, size = 300, raf = 0, t0 = 0, frozen = null, visible = true;
function fit() {
const ca = Math.cos(V.rot), sa = Math.sin(V.rot), q = V.q;
const zc = (V.bodyZ + V.tileZ) * 0.5;
const u = (x, y, z) => [x * ca - y * sa, (x * sa + y * ca) * q - (z - zc) * V.zk];
const x0 = -V.pad, x1 = V.n + V.pad, pts = [];
for (const z of [0, -V.slabZ, V.bodyZ + V.tileZ * (1 + V.rise)])
for (const c of [[x0, x0], [x1, x0], [x1, x1], [x0, x1]]) pts.push(u(c[0], c[1], z));
let mx = 0, my = 0;
for (const p of pts) { mx += p[0]; my += p[1]; }
mx /= pts.length; my /= pts.length;
let mr = 0;
for (const p of pts) mr = Math.max(mr, Math.hypot(p[0] - mx, p[1] - my));
const s = (size * 0.5 * V.fill) / mr, bus = [];
if (V.bus) {
const e = x1 + 0.02, out = 1.15, at = [0.26, 0.74, 0.5];
for (let k = 0; k < V.bus; k++) {
const t = x0 + (x1 - x0) * at[k];
if (k < 2) bus.push([[e, t], [e + out, t]]);
else bus.push([[t, e], [t, e + out]]);
}
}
return { u, s, bus, ox: size / 2 - mx * s, oy: size / 2 - my * s };
}
const P = (x, y, z) => { const p = S.u(x, y, z); return [S.ox + p[0] * S.s, S.oy + p[1] * S.s]; };
const lw = (k) => Math.max(0.55, S.s * k);
function poly(x, p, close) {
x.beginPath();
x.moveTo(p[0][0], p[0][1]);
for (let i = 1; i < p.length; i++) x.lineTo(p[i][0], p[i][1]);
if (close) x.closePath();
}
function quad(x, p, style, stroke, w) {
poly(x, p, true);
if (style) { x.fillStyle = style; x.fill(); }
if (stroke) { x.strokeStyle = stroke; x.lineWidth = w; x.stroke(); }
}
function box(x, X0, Y0, X1, Y1, z0, z1, top, edge) {
const p0 = P(X0, Y0, z1), p1 = P(X1, Y0, z1), p2 = P(X1, Y1, z1), p3 = P(X0, Y1, z1);
if (V.sides) {
const b1 = P(X1, Y0, z0), b2 = P(X1, Y1, z0), b3 = P(X0, Y1, z0);
quad(x, [p3, p2, b2, b3], K.face(top[0], 0.46));
quad(x, [p1, p2, b2, b1], K.face(top[0], 0.26));
} else {
const o = lw(0.03);
quad(x, [[p0[0] + o, p0[1] + o], [p1[0] + o, p1[1] + o],
[p2[0] + o, p2[1] + o], [p3[0] + o, p3[1] + o]], K.shadow);
}
quad(x, [p0, p1, p2, p3], col(top[0]), edge, lw(0.007));
return [p0, p1, p2, p3];
}
function node(x, i, j, heat, accIdx) {
const h = V.hw, cx = i + 0.5, cy = j + 0.5;
const X0 = cx - h, X1 = cx + h, Y0 = cy - h, Y1 = cy + h;
box(x, X0, Y0, X1, Y1, 0, V.bodyZ, [K.sub[0]], K.bodyEdge);
const w = (2 * h - 2 * V.ip - V.ig) / 2, zb = V.bodyZ;
for (let s = 0; s <= 2; s++) {
for (let a = 0; a < 2; a++) {
const b = s - a;
if (b < 0 || b > 1) continue;
const ax = X0 + V.ip + a * (w + V.ig), ay = Y0 + V.ip + b * (w + V.ig);
const k = V.split ? ((a ^ b) ^ accIdx) & 1 : accIdx;
const tint = heat > 0.02 ? mix(K.sub[(a + b) & 1], K.acc[k], heat * V.accK) : K.sub[(a + b) & 1];
const z1 = zb + V.tileZ * (1 + heat * V.rise);
box(x, ax, ay, ax + w, ay + w, zb, z1, [tint],
heat > 0.02 ? col(K.acc[k], 0.35 + 0.45 * heat) : col(K.dark ? [0, 0, 0] : K.ink, K.hair));
if (V.pins && heat < 0.02) {
const c0 = P(ax, ay, z1), c2 = P(ax + w, ay + w, z1);
x.fillStyle = K.pin;
x.beginPath(); x.arc((c0[0] + c2[0]) / 2, (c0[1] + c2[1]) / 2, lw(0.016), 0, 7); x.fill();
}
}
}
if (V.glow && heat > 0.05) {
const p = P(cx, cy, zb + V.tileZ), r = S.s * 1.0;
const gr = x.createRadialGradient(p[0], p[1], S.s * 0.08, p[0], p[1], r);
gr.addColorStop(0, col(K.glow[accIdx], V.glow * heat * (K.dark ? 1 : 1.8)));
gr.addColorStop(1, col(K.glow[accIdx], 0));
x.fillStyle = gr;
x.beginPath(); x.arc(p[0], p[1], r, 0, 7); x.fill();
}
}
function buildCold() {
const d = dpr();
const cv = document.createElement('canvas');
cv.width = Math.round(size * d); cv.height = Math.round(size * d);
const x = cv.getContext('2d');
x.setTransform(d, 0, 0, d, 0, 0);
const x0 = -V.pad, x1 = V.n + V.pad;
const corners = [P(x0, x0, 0), P(x1, x0, 0), P(x1, x1, 0), P(x0, x1, 0)];
const o = lw(V.sides ? 0.12 : 0.035);
x.save();
x.filter = 'blur(' + Math.max(2, S.s * (V.sides ? 0.16 : 0.06)) + 'px)';
poly(x, corners.map((p) => [p[0] + o, p[1] + o * (V.sides ? 0.75 : 1.3)]), true);
x.fillStyle = K.shadow; x.fill();
x.restore();
if (V.sides) {
const z0 = -V.slabZ;
quad(x, [P(x0, x1, 0), P(x1, x1, 0), P(x1, x1, z0), P(x0, x1, z0)], K.plateL);
quad(x, [P(x1, x0, 0), P(x1, x1, 0), P(x1, x1, z0), P(x1, x0, z0)], K.plateR);
}
quad(x, corners, K.plate, K.plateEdge, lw(0.014));
x.strokeStyle = K.vein; x.lineWidth = lw(0.012); x.lineCap = 'butt';
poly(x, (function () {
const p = [];
for (let i = 0; i < V.n; i++) for (let j = 0; j < V.n; j++) {
const zz = V.bodyZ + V.tileZ;
const c = P(i + 0.5, j + 0.5, zz);
if (i + 1 < V.n) { p.push(c, P(i + 1.5, j + 0.5, zz)); }
if (j + 1 < V.n) { p.push(c, P(i + 0.5, j + 1.5, zz)); }
}
return p;
})());
x.stroke();
if (V.bus) {
x.strokeStyle = K.bus; x.lineWidth = lw(0.042); x.lineCap = 'round';
for (const b of S.bus) {
const a = P(b[0][0], b[0][1], 0), c = P(b[1][0], b[1][1], 0);
x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(c[0], c[1]); x.stroke();
x.fillStyle = K.plate; x.strokeStyle = K.bus; x.lineWidth = lw(0.012);
x.beginPath(); x.arc(a[0], a[1], lw(0.05), 0, 7); x.fill(); x.stroke();
x.fillStyle = K.bus;
x.beginPath(); x.arc(c[0], c[1], lw(0.032), 0, 7); x.fill();
}
}
for (let j = 0; j < V.n; j++) for (let i = 0; i < V.n; i++) node(x, i, j, 0, 0);
if (V.grain) {
const n2 = 96, gc = document.createElement('canvas');
gc.width = gc.height = n2;
const gx = gc.getContext('2d'), d2 = gx.createImageData(n2, n2);
for (let i = 0; i < d2.data.length; i += 4) {
const v = (hash(i) * 255) | 0;
d2.data[i] = d2.data[i + 1] = d2.data[i + 2] = v; d2.data[i + 3] = 255;
}
gx.putImageData(d2, 0, 0);
x.save();
poly(x, corners, true);
x.clip();
x.globalAlpha = V.grain;
x.fillStyle = x.createPattern(gc, 'repeat');
x.fillRect(0, 0, size, size);
x.restore();
}
return cv;
}
const AX = [[1, 0], [-1, 0], [0, 1], [0, -1]];
function events(T) {
const out = [];
if (V.mode !== 'wave') for (let st = 0; st < 2; st++) {
const per = st ? V.period2 : V.period;
const kA = Math.max(0, Math.floor((T - V.life) / per)), kB = Math.floor(T / per);
for (let k = kA; k <= kB; k++) {
const seed = 1013 * (st + 1) + 7919 * k + V.n * 31;
const age = T - (k * per + (hash(seed) - 0.5) * per * 0.35);
if (age < 0 || age > V.life) continue;
out.push(clusterEv(seed, age));
}
}
if (V.mode === 'wave') for (const w of waveEv(T)) out.push(w);
if (V.maxHot) {
for (const e of out) e.score = e.hot.reduce((m, c) => Math.max(m, c[2]), 0);
out.sort((a, b) => b.score - a.score);
const keep = [];
let cnt = 0;
for (const e of out) {
if (keep.length && cnt + e.hot.length > V.maxHot) continue;
cnt += e.hot.length;
keep.push(e);
}
return keep;
}
return out;
}
const SHAPES = [
[[0, 0], [1, 0], [0, 1], [1, 1]],
[[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]],
[[0, 0], [1, 0], [2, 0], [2, 1]],
[[0, 0], [1, 0], [0, 1], [0, 2]],
[[0, 0], [1, 0], [0, 1], [1, 1], [0, 2], [1, 2]],
[[0, 0], [1, 0], [1, 1]],
];
function clusterEv(seed, age) {
const n = V.n, mode = V.mode;
const ax = (hash(seed + 2) * 4) | 0, dx = AX[ax][0], dy = AX[ax][1];
const px = -dy, py = dx;
const cells = [];
const add = (a, b, d, acc) => {
if (a >= 0 && b >= 0 && a < n && b < n) cells.push([a, b, d || 0, acc || 0]);
};
const i0 = (1 + hash(seed + 3) * (n - 3)) | 0, j0 = (1 + hash(seed + 4) * (n - 3)) | 0;
const acc0 = (hash(seed + 8) * 2) | 0;
let pair = null;
if (mode === 'pair') {
const bx = clamp(i0 + ((hash(seed + 5) * 5) | 0) - 2, 0, n - 1);
const by = clamp(j0 + ((hash(seed + 6) * 5) | 0) - 2, 0, n - 1);
add(i0, j0, 0, acc0); add(i0 + dx, j0 + dy, 0.06, acc0);
add(bx, by, 0.20, acc0 ^ 1); add(bx + px, by + py, 0.26, acc0 ^ 1);
pair = [i0, j0, bx, by];
} else if (mode === 'ripple') {
add(i0, j0, 0, acc0);
for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
if (!a && !b) continue;
if (hash(seed + 7 + a * 3 + b * 5) > 0.62) continue;
add(i0 + a, j0 + b, 0.10 + 0.14 * Math.max(Math.abs(a), Math.abs(b)), acc0);
}
} else {
const sh = SHAPES[(hash(seed + 1) * SHAPES.length) | 0];
for (let r = 0; r < sh.length; r++) {
add(i0 + sh[r][0] * dx + sh[r][1] * px, j0 + sh[r][0] * dy + sh[r][1] * py,
0.05 * r + hash(seed + 10 + r) * 0.08, acc0);
}
}
if (!cells.length) cells.push([i0, j0, 0, acc0]);
const hot = [];
for (let r = 0; r < cells.length; r++) {
const c = cells[r], on = c[2] + hash(seed + 9 + r) * 0.08;
const heat = sm((age - on) / 0.34) * (1 - sm((age - (V.life - 0.9)) / 0.85));
if (heat > 0.02) hot.push([c[0], c[1], heat, c[3]]);
}
return { hot, links: links(seed, age, cells, acc0, dx, dy, px, py, pair), acc: acc0 };
}
function links(seed, age, cells, acc0, dx, dy, px, py, pair) {
const L = V.line, n = V.n, out = [], seen = {};
const grow = sm((age - 0.1) / L.grow);
const end = V.life * 0.8;
const fade = 1 - sm((age - (end - L.fade)) / L.fade);
if (grow <= 0.01 || fade <= 0.01) return out;
const u = grow * fade;
const put = (pts, acc) => {
const key = pts.map((p) => p.join(',')).join(';');
if (seen[key] || pts.length < 2 || out.length >= L.n + 1) return;
seen[key] = 1;
out.push({ pts, u, acc });
};
const inSet = {};
for (const c of cells) inSet[c[0] + ',' + c[1]] = 1;
const dirs = pair ? [] : [[dx, dy]];
if (hash(seed + 17) > 0.55) dirs.push([-dx, -dy]);
for (const d of dirs) {
for (const c of cells) {
if (inSet[(c[0] + d[0]) + ',' + (c[1] + d[1])]) continue;
let st = 1 + ((hash(seed + 13 + c[0] * 7 + c[1] * 13) * L.len) | 0);
while (st > 0 && (c[0] + d[0] * st < 0 || c[0] + d[0] * st >= n ||
c[1] + d[1] * st < 0 || c[1] + d[1] * st >= n)) st--;
if (!st) continue;
put([[c[0] + 0.5, c[1] + 0.5], [c[0] + d[0] * st + 0.5, c[1] + d[1] * st + 0.5]],
hash(seed + 19) > 0.7 ? acc0 ^ 1 : acc0);
}
}
if (pair) {
const nb = 2 + ((hash(seed + 11) * (L.n - 1)) | 0);
const [ai, aj, bi, bj] = pair;
for (let r = 0; r < nb; r++) {
const off = r - ((nb - 1) >> 1);
const A = [ai + px * off, aj + py * off], B = [bi + px * off, bj + py * off];
if (A[0] < 0 || A[1] < 0 || A[0] >= n || A[1] >= n) continue;
if (B[0] < 0 || B[1] < 0 || B[0] >= n || B[1] >= n) continue;
const pts = [[A[0] + 0.5, A[1] + 0.5]];
if (A[0] !== B[0]) pts.push([B[0] + 0.5, A[1] + 0.5]);
if (A[1] !== B[1]) pts.push([B[0] + 0.5, B[1] + 0.5]);
put(pts, acc0);
}
}
return out;
}
function waveEv(T) {
const tt = V.life * 0.8, per = tt * 1.35, out = [];
for (let st = 0; st < 2; st++) {
const t0 = st * per * 0.62;
const cA = Math.max(0, Math.floor((T - t0 - V.life) / per)), cB = Math.floor((T - t0) / per);
for (let cyc = cA; cyc <= cB; cyc++) {
const seed = 313 + cyc * 613 + st * 97;
const age = T - t0 - cyc * per;
const f = clamp(age / tt, 0, 1) * (2 * V.n + 1) - 1;
const off = (hash(seed) * (V.n - 4)) | 0, span = 2 + ((hash(seed + 1) * 2) | 0);
const fade = 1 - sm((age - tt * 0.55) / (tt * 0.45));
const hot = [], cells = [];
for (let i = off; i <= off + span && i < V.n; i++) {
const j = Math.round(f - i), e = Math.abs(f - i - j);
if (e > 0.5 || j < 0 || j >= V.n) continue;
const heat = (1 - e / 0.5) * fade;
if (heat > 0.02) { hot.push([i, j, heat, (hash(seed + 2 + i) * 2) | 0]); cells.push([i, j]); }
}
const links = [], grow = sm((age - 0.05) / V.line.grow), u = grow * fade;
if (u > 0.01) {
for (let r = 0; r < cells.length; r++) {
const c = cells[r], dx = r & 1 ? 1 : 0, dy = 1 - dx;
const sg = hash(seed + 9 + r) > 0.5 ? 1 : -1;
let steps = 1 + ((hash(seed + 5 + r) * V.line.len) | 0);
while (steps > 0 && (c[0] + dx * sg * steps < 0 || c[0] + dx * sg * steps >= V.n ||
c[1] + dy * sg * steps < 0 || c[1] + dy * sg * steps >= V.n)) steps--;
if (!steps) continue;
links.push({ pts: [[c[0] + 0.5, c[1] + 0.5],
[c[0] + dx * sg * steps + 0.5, c[1] + dy * sg * steps + 0.5]],
u, acc: (hash(seed + 3 + r) * 2) | 0 });
}
}
out.push({ hot, links });
}
}
return out;
}
function busShots(T) {
const out = [];
if (!V.bus) return out;
for (let st = 0; st < V.bus; st++) {
const per = 2.6 + st * 1.1;
const kA = Math.max(0, Math.floor((T - 2.6) / per)), kB = Math.floor(T / per);
for (let k = kA; k <= kB; k++) {
const seed = 5501 + st * 977 + k * 4111;
const age = T - (k * per + (hash(seed) - 0.5) * per * 0.4);
if (age < 0 || age > 2.4) continue;
out.push([st, clamp(age / 0.9, 0, 1), sm(age / 0.25) * (1 - sm((age - 1.6) / 0.8))]);
}
}
return out;
}
function pathAt(pts, u) {
let tot = 0; const seg = [];
for (let i = 0; i < pts.length - 1; i++) {
const d = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
seg.push(d); tot += d;
}
let t = u * tot;
for (let i = 0; i < seg.length; i++) {
if (t <= seg[i] || i === seg.length - 1) {
const k = seg[i] ? clamp(t / seg[i], 0, 1) : 1;
return [lerp(pts[i][0], pts[i + 1][0], k), lerp(pts[i][1], pts[i + 1][1], k)];
}
t -= seg[i];
}
return pts[pts.length - 1];
}
function frame(T) {
const d = dpr();
g0.setTransform(d, 0, 0, d, 0, 0);
g0.clearRect(0, 0, size, size);
if (cold) g0.drawImage(cold, 0, 0, size, size);
const shots = events(T), L = V.line, z = V.bodyZ + V.tileZ * 1.02;
g0.lineCap = 'round'; g0.lineJoin = 'round';
const hotList = [];
for (const e of shots) for (const c of e.hot) hotList.push(c);
hotList.sort((a, b) => (a[0] + a[1]) - (b[0] + b[1]) || a[0] - b[0]);
for (const c of hotList) node(g0, c[0], c[1], c[2], c[3]);
for (const e of shots) for (const k of e.links) {
const c = K.line[k.acc & 1];
const pts = [P(k.pts[0][0], k.pts[0][1], z)];
for (let i = 1; i < k.pts.length; i++) pts.push(P(k.pts[i][0], k.pts[i][1], z));
const head = pathAt(k.pts, k.u);
pts.push(P(head[0], head[1], z));
g0.strokeStyle = col(c, 0.3 + 0.5 * k.u);
g0.lineWidth = lw(L.w);
poly(g0, pts, false); g0.stroke();
g0.fillStyle = col(c, 0.5 + 0.45 * k.u);
g0.beginPath(); g0.arc(pts[pts.length - 1][0], pts[pts.length - 1][1], lw(L.dot), 0, 7); g0.fill();
g0.beginPath(); g0.arc(pts[0][0], pts[0][1], lw(L.dot * 0.7), 0, 7); g0.fill();
}
for (const s2 of busShots(T)) {
const b = S.bus[s2[0]], a = P(b[0][0], b[0][1], 0), c = P(b[1][0], b[1][1], 0);
const u = s2[1], e = Math.max(0, u - 0.32);
g0.strokeStyle = col(K.line[s2[0] & 1], 0.85 * s2[2]);
g0.lineWidth = lw(0.045);
g0.beginPath();
g0.moveTo(lerp(a[0], c[0], e), lerp(a[1], c[1], e));
g0.lineTo(lerp(a[0], c[0], u), lerp(a[1], c[1], u));
g0.stroke();
}
}
function resize() {
const box2 = canvas.getBoundingClientRect();
const css = Math.max(80, Math.round(Math.min(box2.width || 300, box2.height || 300)));
size = Math.min(css, Math.floor(1024 / dpr()));
canvas.width = Math.round(size * dpr());
canvas.height = Math.round(size * dpr());
S = fit();
cold = buildCold();
draw();
}
function draw() { frame(frozen != null ? frozen : (performance.now() - t0) / 1000); }
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
function loop() {
raf = 0;
if (!canvas.isConnected || frozen != null) return;
if (!visible || document.hidden) return;
draw();
raf = requestAnimationFrame(loop);
}
function start() { if (!raf && !reduce.matches && frozen == null) { t0 = performance.now(); raf = requestAnimationFrame(loop); } }
function stop() { if (raf) cancelAnimationFrame(raf); raf = 0; }
function restyle() { K = palette(V, opts.theme || 'auto', canvas); cold = buildCold(); draw(); }
const mo = new MutationObserver(restyle);
mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
let io = null;
if ('IntersectionObserver' in window) {
io = new IntersectionObserver((en) => { visible = en[0].isIntersecting; if (visible) start(); else stop(); }, { threshold: 0.02 });
io.observe(canvas);
}
const onVis = () => { if (!document.hidden && visible) start(); else stop(); };
document.addEventListener('visibilitychange', onVis);
const onResize = () => resize();
addEventListener('resize', onResize);
if (reduce.matches || opts.freeze != null) frozen = opts.freeze != null ? opts.freeze : 1.15;
resize();
if (frozen == null) start();
return {
seek(t) { frozen = t; stop(); draw(); return this; },
play() { frozen = null; start(); return this; },
redraw() { draw(); return this; },
setVariant(v) { V = LOOKS[v] || V; opts.variant = v; resize(); return this; },
theme(t) { opts.theme = t; restyle(); return this; },
destroy() {
stop(); mo.disconnect();
if (io) io.disconnect();
removeEventListener('resize', onResize);
document.removeEventListener('visibilitychange', onVis);
},
};
}
global.initHeroMoe = initHeroMoe;
global.HERO_MOE_LOOKS = Object.keys(LOOKS);
global.HERO_MOE_TITLES = Object.keys(LOOKS).map((k) => [k, LOOKS[k].title]);
function autoinit() {
const q = new URLSearchParams(location.search);
document.querySelectorAll('canvas[data-hero-moe]').forEach((c) => {
if (c.__moe) return;
c.__moe = initHeroMoe(c, {
variant: c.dataset.heroMoe,
theme: c.dataset.heroTheme || q.get('theme') || undefined,
freeze: q.has('freeze') ? parseFloat(q.get('freeze')) : undefined,
});
});
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', autoinit);
else autoinit();
})(typeof window !== 'undefined' ? window : this);