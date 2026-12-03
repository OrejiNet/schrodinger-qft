# Simulación cuántica de la ecuación de Schrödinger

![Paquete de onda atravesando una barrera por efecto túnel, simulado con el método split-operator](figures/fondo_proyecto.png)

**Evolución de una partícula en 1D mediante el método *split-operator* y la transformada cuántica de Fourier (QFT)**

Trabajo final del curso *Introducción a la Computación Cuántica* (SADIO, 2026).

- **Autor:** Cristopher Angulo Ahumada
- **Docente:** Dr. Federico Holik

## Idea

Se simula la ecuación de Schrödinger dependiente del tiempo para una partícula en una dimensión (unidades ħ = m = 1):

```
i ∂ψ/∂t = −½ ∂²ψ/∂x² + V(x) ψ
```

La función de onda, discretizada en N = 2ⁿ puntos, se guarda en **n qubits**. Cada paso de tiempo alterna fases diagonales con la QFT (fórmula de Trotter–Strang):

```
|ψ(t+Δt)⟩ ≈ e^{−iVΔt/2} · QFT† · e^{−ik²Δt/2} · QFT · e^{−iVΔt/2} |ψ(t)⟩
```

| | Clásico (FFT) | Cuántico (QFT) |
|---|---|---|
| Memoria | N números complejos | n = log₂ N qubits |
| Operaciones por paso | O(N log N) | O(log² N) compuertas |
| Lectura de ψ | directa | estadística (*shots*) |

## Casos de prueba

| Caso | Potencial | Qué se observa |
|---|---|---|
| 1 · Partícula libre | V = 0 | El paquete avanza y se ensancha (solución analítica) |
| 2 · Oscilador armónico | V ∝ x² | El paquete oscila como un péndulo |
| 3 · Barrera / doble pozo *(opcional)* | barrera | Efecto túnel |

Cada caso se corre con n = 3 a 6 qubits en: simulador ideal, simulador con *shots*, simulador con ruido de IBM y hardware real de IBM.

**Métricas:** fidelidad |⟨ψ_QFT|ψ_FFT⟩|², error en ⟨x⟩(t), profundidad del circuito y número de compuertas de dos qubits.

### Sobre la imagen

La imagen de portada es física real, generada con [`src/fondo.py`](src/fondo.py). Un paquete de onda gaussiano choca contra una barrera de potencial y se evoluciona con el mismo método *split-operator*, usando la FFT clásica. Cada línea es |ψ(x, t)|² en un instante, y el tiempo avanza desde el fondo hacia el frente. Se ven las franjas de interferencia entre la onda incidente y la reflejada, y al frente la parte reflejada (izquierda) y la transmitida por efecto túnel (derecha). La línea del frente está muestreada en 64 puntos, la malla de 2⁶ que cabe en 6 qubits.

Para generarla: `python src/fondo.py` (1920×1080) o `python src/fondo.py --4k` (3840×2160).

## Estructura

```
├── docs/
│   ├── propuesta/    Propuesta aprobada (LaTeX + PDF)
│   └── monografia/   Monografía final (4–5 carillas)
├── notebooks/        Notebooks de experimentos
├── src/              Código reutilizable (solver clásico, circuitos)
├── figures/          Figuras y animaciones generadas
└── papers/           Literatura de referencia (solo local, no se sube)
```

## Instalación

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
```

## Plazos

| Fecha | Entrega |
|---|---|
| 1 dic 2026 | Propuesta aprobada |
| 19 dic 2026 | Monografía final |

## Referencias

1. G. Benenti & G. Strini, *Quantum simulation of the single-particle Schrödinger equation*, Am. J. Phys. **76**, 657 (2008). [arXiv:0709.1704](https://arxiv.org/abs/0709.1704)
2. C. Zalka, *Simulating quantum systems on a quantum computer*, Proc. R. Soc. A **454**, 313 (1998). [arXiv:quant-ph/9603026](https://arxiv.org/abs/quant-ph/9603026)
3. I. Kassal *et al.*, *Polynomial-time quantum algorithm for the simulation of chemical dynamics*, PNAS **105**, 18681 (2008). [arXiv:0801.2986](https://arxiv.org/abs/0801.2986)
4. A. T. Sornborger, *Quantum simulation of tunneling in small systems*, Sci. Rep. **2**, 597 (2012). [arXiv:1202.1536](https://arxiv.org/abs/1202.1536)
5. P. Mocz & A. Szasz, *Towards cosmological simulations of dark matter on quantum computers*, [arXiv:2101.05821](https://arxiv.org/abs/2101.05821) (2021).
6. M. A. Nielsen & I. L. Chuang, *Quantum Computation and Quantum Information*, Cambridge University Press (2010), caps. 4.7 y 5.
