"""Fondo de pantalla 16:9 del proyecto 'Simulación cuántica de la ecuación de Schrödinger'.

Todo lo que se ve es física real del proyecto:
  - Un paquete de onda gaussiano choca contra una barrera de potencial (efecto túnel).
    Se evoluciona con el mismo método split-operator del trabajo, usando la FFT
    clásica en lugar de la QFT.
  - Cada línea es |psi(x, t)|^2 en un instante; el tiempo avanza desde el fondo
    hacia el frente. Se ven la parte transmitida, la reflejada y las franjas de
    interferencia entre la onda incidente y la reflejada.
  - La línea del frente se muestra como 64 puntos: la malla de 2^6 que cabe en 6 qubits.
  - Abajo, un paso de tiempo del circuito: e^{-iV dt/2} · QFT · e^{-ik^2 dt/2} · QFT† · e^{-iV dt/2}.

Uso:
    python src/fondo.py            # 1920x1080
    python src/fondo.py --4k       # 3840x2160
"""
import os
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch

SCALE = 2 if "--4k" in sys.argv else 1
W, H = 1920, 1080
OUT = os.path.join(os.path.dirname(__file__), "..", "figures",
                   "fondo_proyecto_4k.png" if SCALE == 2 else "fondo_proyecto.png")
BG = "#04050d"

# ---------------------------------------------------------------- física
# Unidades hbar = m = 1. Malla periódica, como en la QFT.
N, L = 2048, 80.0
x = np.linspace(-L / 2, L / 2, N, endpoint=False)
dx = x[1] - x[0]
k = 2 * np.pi * np.fft.fftfreq(N, d=dx)

x0, sigma, k0 = -11.0, 1.8, 2.2                      # paquete incidente
V = 2.6 * np.exp(-(x / 0.55) ** 2)                    # barrera gaussiana en x = 0
psi = np.exp(-((x - x0) ** 2) / (4 * sigma ** 2) + 1j * k0 * x)
psi /= np.sqrt(np.sum(np.abs(psi) ** 2) * dx)

dt, T_total, n_lines = 0.004, 8.6, 72
steps = int(round(T_total / dt))
every = steps // (n_lines - 1)
half_V = np.exp(-1j * V * dt / 2)
kin = np.exp(-1j * k ** 2 * dt / 2)

frames = [np.abs(psi) ** 2]
for s in range(1, steps + 1):                         # split-operator (Strang)
    psi = half_V * np.fft.ifft(kin * np.fft.fft(half_V * psi))
    if s % every == 0 and len(frames) < n_lines:
        frames.append(np.abs(psi) ** 2)
frames = np.array(frames)

# ventana visible
mask = (x > -24) & (x < 24)
xv, frames = x[mask], frames[:, mask]
rho = (frames / frames.max()) ** 0.75                # realza la parte transmitida

# ---------------------------------------------------------------- lienzo
fig = plt.figure(figsize=(W / 100, H / 100), dpi=100 * SCALE)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")
fig.patch.set_facecolor(BG)

# halo de fondo suave, centrado en la barrera
yy, xx = np.mgrid[0:H:4, 0:W:4]
halo = np.exp(-(((xx - 0.5 * W) / 520) ** 2 + ((yy - 0.56 * H) / 380) ** 2))
ax.imshow(halo, extent=[0, W, 0, H], origin="lower", cmap=LinearSegmentedColormap.from_list(
    "h", [BG, "#0d1236", "#1b1650"]), alpha=0.9, interpolation="bicubic", zorder=0)

# estrellas tenues
rng = np.random.default_rng(3)
ns = 700
ax.scatter(rng.uniform(0, W, ns), rng.uniform(0, H, ns), s=rng.exponential(0.5, ns) * SCALE,
           c="white", alpha=0.35, linewidths=0, zorder=0)

cmap = LinearSegmentedColormap.from_list("tiempo", [
    "#38d9ff", "#5b8cff", "#8d6bff", "#c36bff", "#ff6ad5"])

cx = 0.5 * W
y_back, y_front = 0.80 * H, 0.255 * H
amp = 170.0
for i in range(n_lines):                              # del fondo hacia el frente
    f = i / (n_lines - 1)
    depth = 0.70 + 0.38 * f ** 1.3                    # perspectiva: el frente es más ancho
    base = y_back + (y_front - y_back) * f ** 0.92
    sx = cx + xv * (W * 0.0215) * depth
    sy = base + amp * depth * rho[i]
    col = cmap(f)
    z = 2 + i * 0.01
    # oclusión: rellena bajo la curva con el color de fondo
    ax.fill_between(sx, base - 2, sy, color=BG, alpha=0.92, zorder=z, linewidth=0)
    fade = 0.35 + 0.65 * f
    # brillo (glow) en capas
    for lw, a in ((7.0, 0.035), (3.6, 0.08), (1.9, 0.18)):
        ax.plot(sx, sy, color=col, lw=lw * SCALE, alpha=a * fade, zorder=z, solid_capstyle="round")
    # línea principal: más brillante donde hay más densidad
    pts = np.column_stack([sx, sy]).reshape(-1, 1, 2)
    segs = np.concatenate([pts[:-1], pts[1:]], axis=1)
    rgba = np.tile(col, (len(segs), 1))
    rgba[:, 3] = np.clip((0.35 + 0.9 * rho[i][:-1] ** 0.5) * fade, 0, 1)
    ax.add_collection(LineCollection(segs, colors=rgba, linewidths=1.05 * SCALE, zorder=z + 0.005))

# frente: la misma onda muestreada en 2^6 = 64 puntos (6 qubits)
f, depth = 1.0, 1.08
xs64 = np.linspace(xv[0], xv[-1], 64)
r64 = np.interp(xs64, xv, rho[-1])
sx64 = cx + xs64 * (W * 0.0215) * depth
sy64 = y_front + amp * depth * r64
ax.scatter(sx64, sy64, s=(6 + 22 * r64) * SCALE, color="#ffd6f4", alpha=0.95, zorder=5, linewidths=0)
ax.scatter(sx64, sy64, s=(40 + 120 * r64) * SCALE, color="#ff6ad5", alpha=0.12, zorder=5, linewidths=0)
ax.vlines(sx64, y_front - 6, sy64, colors="#ff6ad5", alpha=0.10, lw=0.8 * SCALE, zorder=4.9)

# barrera: columna luminosa en x = 0
for wdt, a in ((26, 0.05), (10, 0.09), (3, 0.22)):
    ax.add_patch(plt.Rectangle((cx - wdt / 2, y_front - 20), wdt, y_back - y_front + 60,
                               color="#a98bff", alpha=a, zorder=1.5, lw=0))
ax.text(cx, y_back + 52, "V(x)", color="#a98bff", alpha=0.55, ha="center", va="bottom",
        fontsize=12, family="monospace", zorder=6)

# ---------------------------------------------------------------- circuito (abajo)
col_c = "#8fd3ff"
wires = [0.150 * H, 0.118 * H, 0.086 * H, 0.054 * H]
x_a, x_b = 0.08 * W, 0.92 * W
for wy in wires:
    xs = np.linspace(x_a, x_b, 300)
    a = 0.30 * np.sin(np.pi * (xs - x_a) / (x_b - x_a)) ** 0.6
    for (p, q), al in zip(zip(xs[:-1], xs[1:]), a[:-1]):
        ax.plot([p, q], [wy, wy], color=col_c, lw=0.9 * SCALE, alpha=al, zorder=6)
blocks = [(0.26, r"$e^{-iV\Delta t/2}$", "#11163a"), (0.38, "QFT", "#18205a"),
          (0.50, r"$e^{-ik^2\Delta t/2}$", "#11163a"), (0.62, r"QFT$^\dagger$", "#18205a"),
          (0.74, r"$e^{-iV\Delta t/2}$", "#11163a")]
top, bot = wires[0] + 16, wires[-1] - 16
for fx, lab, fc in blocks:
    bw = 118 if "e^" in lab else 78
    gx = fx * W
    ax.add_patch(FancyBboxPatch((gx - bw / 2, bot), bw, top - bot,
                                boxstyle="round,pad=2,rounding_size=7",
                                fc=fc, ec=col_c, lw=1.1 * SCALE, alpha=0.75, zorder=7))
    ax.text(gx, (top + bot) / 2, lab, color=col_c, alpha=0.9, ha="center", va="center",
            fontsize=14 if "QFT" in lab else 13, family="monospace", zorder=8)
for i, wy in enumerate(wires):
    ax.text(x_a - 12, wy, f"q{i}", color=col_c, alpha=0.4, ha="right", va="center",
            fontsize=11, family="monospace", zorder=8)
ax.text(x_b + 12, (top + bot) / 2, r"$\times\, t/\Delta t$", color=col_c, alpha=0.5,
        ha="left", va="center", fontsize=13, zorder=8)

# ecuaciones, discretas, arriba a la derecha (sobre la zona plana)
ax.text(0.955 * W, 0.955 * H,
        r"$i\,\partial_t\psi = -\frac{1}{2}\,\partial_x^2\psi + V(x)\,\psi$",
        color="#cfd8ff", alpha=0.6, ha="right", va="top", fontsize=20, zorder=10)
ax.text(0.955 * W, 0.955 * H - 54, r"$|\psi\rangle=\sum_{j}\,\psi(x_j)\,|j\rangle,\quad j<2^n$",
        color="#cfd8ff", alpha=0.4, ha="right", va="top", fontsize=15, zorder=10)

# viñeta
vy, vx = np.mgrid[0:H:4, 0:W:4]
vig = np.clip(((vx / W - 0.5) ** 2 / 0.32 + (vy / H - 0.55) ** 2 / 0.38), 0, 1) ** 1.6
ax.imshow(np.dstack([np.zeros_like(vig)] * 3 + [0.75 * vig]), extent=[0, W, 0, H],
          origin="lower", interpolation="bicubic", zorder=9)

fig.savefig(OUT, dpi=100 * SCALE, facecolor=BG)
print("guardado:", os.path.abspath(OUT))
