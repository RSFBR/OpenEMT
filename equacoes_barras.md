# Equações nodais por barra

dt = 1e-05 s

## Barra V01

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}0.1056 & -0.03299 & -0.03299 \\ -0.03299 & 0.1056 & -0.03299 \\ -0.03299 & -0.03299 & 0.1056\end{bmatrix}}_{\mathbf{G}_{V01,V01}}\,\begin{bmatrix}v_{\mathrm{V01A}} \\ v_{\mathrm{V01B}} \\ v_{\mathrm{V01C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-0.002285 & 0 & 0.002285 \\ 0.002285 & -0.002285 & 0 \\ 0 & 0.002285 & -0.002285\end{bmatrix}}_{\mathbf{G}_{V01,V05}}\,\begin{bmatrix}v_{\mathrm{V05A}} \\ v_{\mathrm{V05B}} \\ v_{\mathrm{V05C}}\end{bmatrix} \\
& = \mathbf{I}_{V01}(t) \\
& \quad - \underbrace{\begin{bmatrix}-0.03958 & 0 & 0 \\ 0 & -0.03958 & 0 \\ 0 & 0 & -0.03958\end{bmatrix}}_{\mathbf{G}_{V01,VG1}}\,\begin{bmatrix}v_{\mathrm{VG1A}} \\ v_{\mathrm{VG1B}} \\ v_{\mathrm{VG1C}}\end{bmatrix}
\end{aligned}
$$

onde $\mathbf{I}_{V01}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V01,V01}$ = $\begin{bmatrix}0.1056 & -0.03299 & -0.03299 \\ -0.03299 & 0.1056 & -0.03299 \\ -0.03299 & -0.03299 & 0.1056\end{bmatrix}$ S
- $\mathbf{G}_{V01,V05}$ = $\begin{bmatrix}-0.002285 & 0 & 0.002285 \\ 0.002285 & -0.002285 & 0 \\ 0 & 0.002285 & -0.002285\end{bmatrix}$ S
- $\mathbf{G}_{V01,VG1}$ = $\begin{bmatrix}-0.03958 & 0 & 0 \\ 0 & -0.03958 & 0 \\ 0 & 0 & -0.03958\end{bmatrix}$ S

**Equação por fase:**

### Nó V01A  (= X0003A, X0009A)

$$
\begin{aligned}
& 0.1056\,v_{\mathrm{V01A}} - 0.03299\,v_{\mathrm{V01B}} - 0.03299\,v_{\mathrm{V01C}} \\
& - 0.002285\,v_{\mathrm{V05A}} + 0.002285\,v_{\mathrm{V05C}} \\
& = 0.03958\,v_{\mathrm{VG1A}}(t) + I^{h}_{\text{RL VG1A-X0003A}} - I^{h}_{\text{Trafo X0001A w1}} \\
& \quad + I^{h}_{\text{Trafo X0001B w1}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| RL VG1A-X0003A | RL | 3.9583e-02 | $+I^{h}_{\text{RL VG1A-X0003A}}$ |
| R X0009A-terra | R | 1.0000e-08 | — |
| Trafo X0001A | Trafo | 3.2987e-02 | $-I^{h}_{\text{Trafo X0001A w1}}$ |
| Trafo X0001B | Trafo | 3.2987e-02 | $+I^{h}_{\text{Trafo X0001B w1}}$ |

### Nó V01B  (= X0003B, X0009B)

$$
\begin{aligned}
& 0.1056\,v_{\mathrm{V01B}} - 0.03299\,v_{\mathrm{V01A}} - 0.03299\,v_{\mathrm{V01C}} \\
& + 0.002285\,v_{\mathrm{V05A}} - 0.002285\,v_{\mathrm{V05B}} \\
& = 0.03958\,v_{\mathrm{VG1B}}(t) + I^{h}_{\text{RL VG1B-X0003B}} - I^{h}_{\text{Trafo X0001B w1}} \\
& \quad + I^{h}_{\text{Trafo X0001C w1}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| RL VG1B-X0003B | RL | 3.9583e-02 | $+I^{h}_{\text{RL VG1B-X0003B}}$ |
| R X0009B-terra | R | 1.0000e-08 | — |
| Trafo X0001B | Trafo | 3.2987e-02 | $-I^{h}_{\text{Trafo X0001B w1}}$ |
| Trafo X0001C | Trafo | 3.2987e-02 | $+I^{h}_{\text{Trafo X0001C w1}}$ |

### Nó V01C  (= X0003C, X0009C)

$$
\begin{aligned}
& 0.1056\,v_{\mathrm{V01C}} - 0.03299\,v_{\mathrm{V01A}} - 0.03299\,v_{\mathrm{V01B}} \\
& + 0.002285\,v_{\mathrm{V05B}} - 0.002285\,v_{\mathrm{V05C}} \\
& = 0.03958\,v_{\mathrm{VG1C}}(t) + I^{h}_{\text{RL VG1C-X0003C}} + I^{h}_{\text{Trafo X0001A w1}} \\
& \quad - I^{h}_{\text{Trafo X0001C w1}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| RL VG1C-X0003C | RL | 3.9583e-02 | $+I^{h}_{\text{RL VG1C-X0003C}}$ |
| R X0009C-terra | R | 1.0000e-08 | — |
| Trafo X0001A | Trafo | 3.2987e-02 | $+I^{h}_{\text{Trafo X0001A w1}}$ |
| Trafo X0001C | Trafo | 3.2987e-02 | $-I^{h}_{\text{Trafo X0001C w1}}$ |

---

## Barra V02

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}0.0754 & -0.02356 & -0.02356 \\ -0.02356 & 0.0754 & -0.02356 \\ -0.02356 & -0.02356 & 0.0754\end{bmatrix}}_{\mathbf{G}_{V02,V02}}\,\begin{bmatrix}v_{\mathrm{V02A}} \\ v_{\mathrm{V02B}} \\ v_{\mathrm{V02C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-0.001632 & 0 & 0.001632 \\ 0.001632 & -0.001632 & 0 \\ 0 & 0.001632 & -0.001632\end{bmatrix}}_{\mathbf{G}_{V02,V11}}\,\begin{bmatrix}v_{\mathrm{V11A}} \\ v_{\mathrm{V11B}} \\ v_{\mathrm{V11C}}\end{bmatrix} \\
& = \mathbf{I}_{V02}(t) \\
& \quad - \underbrace{\begin{bmatrix}-0.02827 & 0 & 0 \\ 0 & -0.02827 & 0 \\ 0 & 0 & -0.02827\end{bmatrix}}_{\mathbf{G}_{V02,VG2}}\,\begin{bmatrix}v_{\mathrm{VG2A}} \\ v_{\mathrm{VG2B}} \\ v_{\mathrm{VG2C}}\end{bmatrix}
\end{aligned}
$$

onde $\mathbf{I}_{V02}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V02,V02}$ = $\begin{bmatrix}0.0754 & -0.02356 & -0.02356 \\ -0.02356 & 0.0754 & -0.02356 \\ -0.02356 & -0.02356 & 0.0754\end{bmatrix}$ S
- $\mathbf{G}_{V02,V11}$ = $\begin{bmatrix}-0.001632 & 0 & 0.001632 \\ 0.001632 & -0.001632 & 0 \\ 0 & 0.001632 & -0.001632\end{bmatrix}$ S
- $\mathbf{G}_{V02,VG2}$ = $\begin{bmatrix}-0.02827 & 0 & 0 \\ 0 & -0.02827 & 0 \\ 0 & 0 & -0.02827\end{bmatrix}$ S

**Equação por fase:**

### Nó V02A  (= X0004A, X0010A)

$$
\begin{aligned}
& 0.0754\,v_{\mathrm{V02A}} - 0.02356\,v_{\mathrm{V02B}} - 0.02356\,v_{\mathrm{V02C}} \\
& - 0.001632\,v_{\mathrm{V11A}} + 0.001632\,v_{\mathrm{V11C}} \\
& = 0.02827\,v_{\mathrm{VG2A}}(t) + I^{h}_{\text{RL VG2A-X0004A}} - I^{h}_{\text{Trafo X0002A w1}} \\
& \quad + I^{h}_{\text{Trafo X0002B w1}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| RL VG2A-X0004A | RL | 2.8273e-02 | $+I^{h}_{\text{RL VG2A-X0004A}}$ |
| R X0010A-terra | R | 1.0000e-08 | — |
| Trafo X0002A | Trafo | 2.3562e-02 | $-I^{h}_{\text{Trafo X0002A w1}}$ |
| Trafo X0002B | Trafo | 2.3562e-02 | $+I^{h}_{\text{Trafo X0002B w1}}$ |

### Nó V02B  (= X0004B, X0010B)

$$
\begin{aligned}
& 0.0754\,v_{\mathrm{V02B}} - 0.02356\,v_{\mathrm{V02A}} - 0.02356\,v_{\mathrm{V02C}} \\
& + 0.001632\,v_{\mathrm{V11A}} - 0.001632\,v_{\mathrm{V11B}} \\
& = 0.02827\,v_{\mathrm{VG2B}}(t) + I^{h}_{\text{RL VG2B-X0004B}} - I^{h}_{\text{Trafo X0002B w1}} \\
& \quad + I^{h}_{\text{Trafo X0002C w1}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| RL VG2B-X0004B | RL | 2.8273e-02 | $+I^{h}_{\text{RL VG2B-X0004B}}$ |
| R X0010B-terra | R | 1.0000e-08 | — |
| Trafo X0002B | Trafo | 2.3562e-02 | $-I^{h}_{\text{Trafo X0002B w1}}$ |
| Trafo X0002C | Trafo | 2.3562e-02 | $+I^{h}_{\text{Trafo X0002C w1}}$ |

### Nó V02C  (= X0004C, X0010C)

$$
\begin{aligned}
& 0.0754\,v_{\mathrm{V02C}} - 0.02356\,v_{\mathrm{V02A}} - 0.02356\,v_{\mathrm{V02B}} \\
& + 0.001632\,v_{\mathrm{V11B}} - 0.001632\,v_{\mathrm{V11C}} \\
& = 0.02827\,v_{\mathrm{VG2C}}(t) + I^{h}_{\text{RL VG2C-X0004C}} + I^{h}_{\text{Trafo X0002A w1}} \\
& \quad - I^{h}_{\text{Trafo X0002C w1}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| RL VG2C-X0004C | RL | 2.8273e-02 | $+I^{h}_{\text{RL VG2C-X0004C}}$ |
| R X0010C-terra | R | 1.0000e-08 | — |
| Trafo X0002A | Trafo | 2.3562e-02 | $+I^{h}_{\text{Trafo X0002A w1}}$ |
| Trafo X0002C | Trafo | 2.3562e-02 | $-I^{h}_{\text{Trafo X0002C w1}}$ |

---

## Barra V03

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}0.08042 & -0.02513 & -0.02513 \\ -0.02513 & 0.08042 & -0.02513 \\ -0.02513 & -0.02513 & 0.08042\end{bmatrix}}_{\mathbf{G}_{V03,V03}}\,\begin{bmatrix}v_{\mathrm{V03A}} \\ v_{\mathrm{V03B}} \\ v_{\mathrm{V03C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-0.001741 & 0 & 0.001741 \\ 0.001741 & -0.001741 & 0 \\ 0 & 0.001741 & -0.001741\end{bmatrix}}_{\mathbf{G}_{V03,V09}}\,\begin{bmatrix}v_{\mathrm{V09A}} \\ v_{\mathrm{V09B}} \\ v_{\mathrm{V09C}}\end{bmatrix} \\
& = \mathbf{I}_{V03}(t) \\
& \quad - \underbrace{\begin{bmatrix}-0.03016 & 0 & 0 \\ 0 & -0.03016 & 0 \\ 0 & 0 & -0.03016\end{bmatrix}}_{\mathbf{G}_{V03,VG3}}\,\begin{bmatrix}v_{\mathrm{VG3A}} \\ v_{\mathrm{VG3B}} \\ v_{\mathrm{VG3C}}\end{bmatrix}
\end{aligned}
$$

onde $\mathbf{I}_{V03}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V03,V03}$ = $\begin{bmatrix}0.08042 & -0.02513 & -0.02513 \\ -0.02513 & 0.08042 & -0.02513 \\ -0.02513 & -0.02513 & 0.08042\end{bmatrix}$ S
- $\mathbf{G}_{V03,V09}$ = $\begin{bmatrix}-0.001741 & 0 & 0.001741 \\ 0.001741 & -0.001741 & 0 \\ 0 & 0.001741 & -0.001741\end{bmatrix}$ S
- $\mathbf{G}_{V03,VG3}$ = $\begin{bmatrix}-0.03016 & 0 & 0 \\ 0 & -0.03016 & 0 \\ 0 & 0 & -0.03016\end{bmatrix}$ S

**Equação por fase:**

### Nó V03A  (= X0006A, X0011A)

$$
\begin{aligned}
& 0.08042\,v_{\mathrm{V03A}} - 0.02513\,v_{\mathrm{V03B}} - 0.02513\,v_{\mathrm{V03C}} \\
& - 0.001741\,v_{\mathrm{V09A}} + 0.001741\,v_{\mathrm{V09C}} \\
& = 0.03016\,v_{\mathrm{VG3A}}(t) + I^{h}_{\text{RL VG3A-X0006A}} - I^{h}_{\text{Trafo X0005A w1}} \\
& \quad + I^{h}_{\text{Trafo X0005B w1}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| RL VG3A-X0006A | RL | 3.0158e-02 | $+I^{h}_{\text{RL VG3A-X0006A}}$ |
| R X0011A-terra | R | 1.0000e-08 | — |
| Trafo X0005A | Trafo | 2.5133e-02 | $-I^{h}_{\text{Trafo X0005A w1}}$ |
| Trafo X0005B | Trafo | 2.5133e-02 | $+I^{h}_{\text{Trafo X0005B w1}}$ |

### Nó V03B  (= X0006B, X0011B)

$$
\begin{aligned}
& 0.08042\,v_{\mathrm{V03B}} - 0.02513\,v_{\mathrm{V03A}} - 0.02513\,v_{\mathrm{V03C}} \\
& + 0.001741\,v_{\mathrm{V09A}} - 0.001741\,v_{\mathrm{V09B}} \\
& = 0.03016\,v_{\mathrm{VG3B}}(t) + I^{h}_{\text{RL VG3B-X0006B}} - I^{h}_{\text{Trafo X0005B w1}} \\
& \quad + I^{h}_{\text{Trafo X0005C w1}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| RL VG3B-X0006B | RL | 3.0158e-02 | $+I^{h}_{\text{RL VG3B-X0006B}}$ |
| R X0011B-terra | R | 1.0000e-08 | — |
| Trafo X0005B | Trafo | 2.5133e-02 | $-I^{h}_{\text{Trafo X0005B w1}}$ |
| Trafo X0005C | Trafo | 2.5133e-02 | $+I^{h}_{\text{Trafo X0005C w1}}$ |

### Nó V03C  (= X0006C, X0011C)

$$
\begin{aligned}
& 0.08042\,v_{\mathrm{V03C}} - 0.02513\,v_{\mathrm{V03A}} - 0.02513\,v_{\mathrm{V03B}} \\
& + 0.001741\,v_{\mathrm{V09B}} - 0.001741\,v_{\mathrm{V09C}} \\
& = 0.03016\,v_{\mathrm{VG3C}}(t) + I^{h}_{\text{RL VG3C-X0006C}} + I^{h}_{\text{Trafo X0005A w1}} \\
& \quad - I^{h}_{\text{Trafo X0005C w1}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| RL VG3C-X0006C | RL | 3.0158e-02 | $+I^{h}_{\text{RL VG3C-X0006C}}$ |
| R X0011C-terra | R | 1.0000e-08 | — |
| Trafo X0005A | Trafo | 2.5133e-02 | $+I^{h}_{\text{Trafo X0005A w1}}$ |
| Trafo X0005C | Trafo | 2.5133e-02 | $-I^{h}_{\text{Trafo X0005C w1}}$ |

---

## Barra V04

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}0.03016 & -0.009425 & -0.009425 \\ -0.009425 & 0.03016 & -0.009425 \\ -0.009425 & -0.009425 & 0.03016\end{bmatrix}}_{\mathbf{G}_{V04,V04}}\,\begin{bmatrix}v_{\mathrm{V04A}} \\ v_{\mathrm{V04B}} \\ v_{\mathrm{V04C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-6.529\times 10^{-4} & 0 & 6.529\times 10^{-4} \\ 6.529\times 10^{-4} & -6.529\times 10^{-4} & 0 \\ 0 & 6.529\times 10^{-4} & -6.529\times 10^{-4}\end{bmatrix}}_{\mathbf{G}_{V04,V14}}\,\begin{bmatrix}v_{\mathrm{V14A}} \\ v_{\mathrm{V14B}} \\ v_{\mathrm{V14C}}\end{bmatrix} \\
& = \mathbf{I}_{V04}(t) \\
& \quad - \underbrace{\begin{bmatrix}-0.01131 & 0 & 0 \\ 0 & -0.01131 & 0 \\ 0 & 0 & -0.01131\end{bmatrix}}_{\mathbf{G}_{V04,VG4}}\,\begin{bmatrix}v_{\mathrm{VG4A}} \\ v_{\mathrm{VG4B}} \\ v_{\mathrm{VG4C}}\end{bmatrix}
\end{aligned}
$$

onde $\mathbf{I}_{V04}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V04,V04}$ = $\begin{bmatrix}0.03016 & -0.009425 & -0.009425 \\ -0.009425 & 0.03016 & -0.009425 \\ -0.009425 & -0.009425 & 0.03016\end{bmatrix}$ S
- $\mathbf{G}_{V04,V14}$ = $\begin{bmatrix}-6.529\times 10^{-4} & 0 & 6.529\times 10^{-4} \\ 6.529\times 10^{-4} & -6.529\times 10^{-4} & 0 \\ 0 & 6.529\times 10^{-4} & -6.529\times 10^{-4}\end{bmatrix}$ S
- $\mathbf{G}_{V04,VG4}$ = $\begin{bmatrix}-0.01131 & 0 & 0 \\ 0 & -0.01131 & 0 \\ 0 & 0 & -0.01131\end{bmatrix}$ S

**Equação por fase:**

### Nó V04A  (= X0008A, X0012A)

$$
\begin{aligned}
& 0.03016\,v_{\mathrm{V04A}} - 0.009425\,v_{\mathrm{V04B}} - 0.009425\,v_{\mathrm{V04C}} \\
& - 6.529\times 10^{-4}\,v_{\mathrm{V14A}} + 6.529\times 10^{-4}\,v_{\mathrm{V14C}} \\
& = 0.01131\,v_{\mathrm{VG4A}}(t) + I^{h}_{\text{RL VG4A-X0008A}} - I^{h}_{\text{Trafo X0007A w1}} \\
& \quad + I^{h}_{\text{Trafo X0007B w1}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| RL VG4A-X0008A | RL | 1.1309e-02 | $+I^{h}_{\text{RL VG4A-X0008A}}$ |
| R X0012A-terra | R | 1.0000e-08 | — |
| Trafo X0007A | Trafo | 9.4254e-03 | $-I^{h}_{\text{Trafo X0007A w1}}$ |
| Trafo X0007B | Trafo | 9.4254e-03 | $+I^{h}_{\text{Trafo X0007B w1}}$ |

### Nó V04B  (= X0008B, X0012B)

$$
\begin{aligned}
& 0.03016\,v_{\mathrm{V04B}} - 0.009425\,v_{\mathrm{V04A}} - 0.009425\,v_{\mathrm{V04C}} \\
& + 6.529\times 10^{-4}\,v_{\mathrm{V14A}} - 6.529\times 10^{-4}\,v_{\mathrm{V14B}} \\
& = 0.01131\,v_{\mathrm{VG4B}}(t) + I^{h}_{\text{RL VG4B-X0008B}} - I^{h}_{\text{Trafo X0007B w1}} \\
& \quad + I^{h}_{\text{Trafo X0007C w1}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| RL VG4B-X0008B | RL | 1.1309e-02 | $+I^{h}_{\text{RL VG4B-X0008B}}$ |
| R X0012B-terra | R | 1.0000e-08 | — |
| Trafo X0007B | Trafo | 9.4254e-03 | $-I^{h}_{\text{Trafo X0007B w1}}$ |
| Trafo X0007C | Trafo | 9.4254e-03 | $+I^{h}_{\text{Trafo X0007C w1}}$ |

### Nó V04C  (= X0008C, X0012C)

$$
\begin{aligned}
& 0.03016\,v_{\mathrm{V04C}} - 0.009425\,v_{\mathrm{V04A}} - 0.009425\,v_{\mathrm{V04B}} \\
& + 6.529\times 10^{-4}\,v_{\mathrm{V14B}} - 6.529\times 10^{-4}\,v_{\mathrm{V14C}} \\
& = 0.01131\,v_{\mathrm{VG4C}}(t) + I^{h}_{\text{RL VG4C-X0008C}} + I^{h}_{\text{Trafo X0007A w1}} \\
& \quad - I^{h}_{\text{Trafo X0007C w1}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| RL VG4C-X0008C | RL | 1.1309e-02 | $+I^{h}_{\text{RL VG4C-X0008C}}$ |
| R X0012C-terra | R | 1.0000e-08 | — |
| Trafo X0007A | Trafo | 9.4254e-03 | $+I^{h}_{\text{Trafo X0007A w1}}$ |
| Trafo X0007C | Trafo | 9.4254e-03 | $-I^{h}_{\text{Trafo X0007C w1}}$ |

---

## Barra V05

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}-0.002285 & 0.002285 & 0 \\ 0 & -0.002285 & 0.002285 \\ 0.002285 & 0 & -0.002285\end{bmatrix}}_{\mathbf{G}_{V05,V01}}\,\begin{bmatrix}v_{\mathrm{V01A}} \\ v_{\mathrm{V01B}} \\ v_{\mathrm{V01C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}0.2711 & -0.05419 & -0.05419 \\ -0.05419 & 0.2711 & -0.05419 \\ -0.05419 & -0.05419 & 0.2711\end{bmatrix}}_{\mathbf{G}_{V05,V05}}\,\begin{bmatrix}v_{\mathrm{V05A}} \\ v_{\mathrm{V05B}} \\ v_{\mathrm{V05C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-4.359\times 10^{-5} & 1.522\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & -4.359\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & 1.522\times 10^{-5} & -4.359\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V05,V06}}\,\begin{bmatrix}v_{\mathrm{V06A}} \\ v_{\mathrm{V06B}} \\ v_{\mathrm{V06C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V05,V10}}\,\begin{bmatrix}v_{\mathrm{V10A}} \\ v_{\mathrm{V10B}} \\ v_{\mathrm{V10C}}\end{bmatrix} \\
& = \mathbf{I}_{V05}(t)
\end{aligned}
$$

onde $\mathbf{I}_{V05}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V05,V01}$ = $\begin{bmatrix}-0.002285 & 0.002285 & 0 \\ 0 & -0.002285 & 0.002285 \\ 0.002285 & 0 & -0.002285\end{bmatrix}$ S
- $\mathbf{G}_{V05,V05}$ = $\begin{bmatrix}0.2711 & -0.05419 & -0.05419 \\ -0.05419 & 0.2711 & -0.05419 \\ -0.05419 & -0.05419 & 0.2711\end{bmatrix}$ S
- $\mathbf{G}_{V05,V06}$ = $\begin{bmatrix}-4.359\times 10^{-5} & 1.522\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & -4.359\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & 1.522\times 10^{-5} & -4.359\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V05,V10}$ = $\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}$ S

**Equação por fase:**

### Nó V05A

$$
\begin{aligned}
& 0.2711\,v_{\mathrm{V05A}} - 0.002285\,v_{\mathrm{V01A}} + 0.002285\,v_{\mathrm{V01B}} \\
& - 0.05419\,v_{\mathrm{V05B}} - 0.05419\,v_{\mathrm{V05C}} - 4.359\times 10^{-5}\,v_{\mathrm{V06A}} \\
& + 1.522\times 10^{-5}\,v_{\mathrm{V06B}} + 1.522\times 10^{-5}\,v_{\mathrm{V06C}} - 2.906\times 10^{-5}\,v_{\mathrm{V10A}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V10B}} + 1.015\times 10^{-5}\,v_{\mathrm{V10C}} \\
& = I^{h}_{\text{L terra-V05A}} - I^{h}_{\text{PI-s V05A-V10A}} - I^{h}_{\text{PI-C V05-V10 V05A}} \\
& \quad - I^{h}_{\text{PI-s V05A-V06A}} - I^{h}_{\text{PI-C V05-V06 V05A}} + I^{h}_{\text{Trafo X0001B w2}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| L terra-V05A | L | 1.5080e-06 | $+I^{h}_{\text{L terra-V05A}}$ |
| PI-serie V05-V10 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V05A-V10A}}$ |
| PI-C V05-V10 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V05-V10 V05A}}$ |
| PI-serie V05-V06 | PI serie | 4.3594e-05 | $-I^{h}_{\text{PI-s V05A-V06A}}$ |
| PI-C V05-V06 (lado k) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V05-V06 V05A}}$ |
| Trafo X0001B | Trafo | 1.5833e-04 | $+I^{h}_{\text{Trafo X0001B w2}}$ |

### Nó V05B

$$
\begin{aligned}
& 0.2711\,v_{\mathrm{V05B}} - 0.002285\,v_{\mathrm{V01B}} + 0.002285\,v_{\mathrm{V01C}} \\
& - 0.05419\,v_{\mathrm{V05A}} - 0.05419\,v_{\mathrm{V05C}} + 1.522\times 10^{-5}\,v_{\mathrm{V06A}} \\
& - 4.359\times 10^{-5}\,v_{\mathrm{V06B}} + 1.522\times 10^{-5}\,v_{\mathrm{V06C}} + 1.015\times 10^{-5}\,v_{\mathrm{V10A}} \\
& - 2.906\times 10^{-5}\,v_{\mathrm{V10B}} + 1.015\times 10^{-5}\,v_{\mathrm{V10C}} \\
& = I^{h}_{\text{L terra-V05B}} - I^{h}_{\text{PI-s V05B-V10B}} - I^{h}_{\text{PI-C V05-V10 V05B}} \\
& \quad - I^{h}_{\text{PI-s V05B-V06B}} - I^{h}_{\text{PI-C V05-V06 V05B}} + I^{h}_{\text{Trafo X0001C w2}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| L terra-V05B | L | 1.5080e-06 | $+I^{h}_{\text{L terra-V05B}}$ |
| PI-serie V05-V10 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V05B-V10B}}$ |
| PI-C V05-V10 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V05-V10 V05B}}$ |
| PI-serie V05-V06 | PI serie | 4.3594e-05 | $-I^{h}_{\text{PI-s V05B-V06B}}$ |
| PI-C V05-V06 (lado k) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V05-V06 V05B}}$ |
| Trafo X0001C | Trafo | 1.5833e-04 | $+I^{h}_{\text{Trafo X0001C w2}}$ |

### Nó V05C

$$
\begin{aligned}
& 0.2711\,v_{\mathrm{V05C}} + 0.002285\,v_{\mathrm{V01A}} - 0.002285\,v_{\mathrm{V01C}} \\
& - 0.05419\,v_{\mathrm{V05A}} - 0.05419\,v_{\mathrm{V05B}} + 1.522\times 10^{-5}\,v_{\mathrm{V06A}} \\
& + 1.522\times 10^{-5}\,v_{\mathrm{V06B}} - 4.359\times 10^{-5}\,v_{\mathrm{V06C}} + 1.015\times 10^{-5}\,v_{\mathrm{V10A}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V10B}} - 2.906\times 10^{-5}\,v_{\mathrm{V10C}} \\
& = I^{h}_{\text{L terra-V05C}} - I^{h}_{\text{PI-s V05C-V10C}} - I^{h}_{\text{PI-C V05-V10 V05C}} \\
& \quad - I^{h}_{\text{PI-s V05C-V06C}} - I^{h}_{\text{PI-C V05-V06 V05C}} + I^{h}_{\text{Trafo X0001A w2}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| L terra-V05C | L | 1.5080e-06 | $+I^{h}_{\text{L terra-V05C}}$ |
| PI-serie V05-V10 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V05C-V10C}}$ |
| PI-C V05-V10 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V05-V10 V05C}}$ |
| PI-serie V05-V06 | PI serie | 4.3594e-05 | $-I^{h}_{\text{PI-s V05C-V06C}}$ |
| PI-C V05-V06 (lado k) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V05-V06 V05C}}$ |
| Trafo X0001A | Trafo | 1.5833e-04 | $+I^{h}_{\text{Trafo X0001A w2}}$ |

---

## Barra V06

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}-4.359\times 10^{-5} & 1.522\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & -4.359\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & 1.522\times 10^{-5} & -4.359\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V06,V05}}\,\begin{bmatrix}v_{\mathrm{V05A}} \\ v_{\mathrm{V05B}} \\ v_{\mathrm{V05C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}0.596 & -0.1192 & -0.1192 \\ -0.1192 & 0.596 & -0.1192 \\ -0.1192 & -0.1192 & 0.596\end{bmatrix}}_{\mathbf{G}_{V06,V06}}\,\begin{bmatrix}v_{\mathrm{V06A}} \\ v_{\mathrm{V06B}} \\ v_{\mathrm{V06C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-1.453\times 10^{-5} & 5.073\times 10^{-6} & 5.073\times 10^{-6} \\ 5.073\times 10^{-6} & -1.453\times 10^{-5} & 5.073\times 10^{-6} \\ 5.073\times 10^{-6} & 5.073\times 10^{-6} & -1.453\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V06,V07}}\,\begin{bmatrix}v_{\mathrm{V07A}} \\ v_{\mathrm{V07B}} \\ v_{\mathrm{V07C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V06,V10}}\,\begin{bmatrix}v_{\mathrm{V10A}} \\ v_{\mathrm{V10B}} \\ v_{\mathrm{V10C}}\end{bmatrix} \\
& = \mathbf{I}_{V06}(t)
\end{aligned}
$$

onde $\mathbf{I}_{V06}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V06,V05}$ = $\begin{bmatrix}-4.359\times 10^{-5} & 1.522\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & -4.359\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & 1.522\times 10^{-5} & -4.359\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V06,V06}$ = $\begin{bmatrix}0.596 & -0.1192 & -0.1192 \\ -0.1192 & 0.596 & -0.1192 \\ -0.1192 & -0.1192 & 0.596\end{bmatrix}$ S
- $\mathbf{G}_{V06,V07}$ = $\begin{bmatrix}-1.453\times 10^{-5} & 5.073\times 10^{-6} & 5.073\times 10^{-6} \\ 5.073\times 10^{-6} & -1.453\times 10^{-5} & 5.073\times 10^{-6} \\ 5.073\times 10^{-6} & 5.073\times 10^{-6} & -1.453\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V06,V10}$ = $\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}$ S

**Equação por fase:**

### Nó V06A

$$
\begin{aligned}
& 0.596\,v_{\mathrm{V06A}} - 4.359\times 10^{-5}\,v_{\mathrm{V05A}} + 1.522\times 10^{-5}\,v_{\mathrm{V05B}} \\
& + 1.522\times 10^{-5}\,v_{\mathrm{V05C}} - 0.1192\,v_{\mathrm{V06B}} - 0.1192\,v_{\mathrm{V06C}} \\
& - 1.453\times 10^{-5}\,v_{\mathrm{V07A}} + 5.073\times 10^{-6}\,v_{\mathrm{V07B}} + 5.073\times 10^{-6}\,v_{\mathrm{V07C}} \\
& - 2.906\times 10^{-5}\,v_{\mathrm{V10A}} + 1.015\times 10^{-5}\,v_{\mathrm{V10B}} + 1.015\times 10^{-5}\,v_{\mathrm{V10C}} \\
& = I^{h}_{\text{PI-s V05A-V06A}} - I^{h}_{\text{PI-C V05-V06 V06A}} - I^{h}_{\text{PI-s V06A-V07A}} \\
& \quad - I^{h}_{\text{PI-C V06-V07 V06A}} + I^{h}_{\text{RL terra-V06A}} + I^{h}_{\text{L terra-V06A}} \\
& \quad - I^{h}_{\text{PI-s V06A-V10A}} - I^{h}_{\text{PI-C V06-V10 V06A}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V05-V06 | PI serie | 4.3594e-05 | $+I^{h}_{\text{PI-s V05A-V06A}}$ |
| PI-C V05-V06 (lado m) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V05-V06 V06A}}$ |
| PI-serie V06-V07 | PI serie | 1.4531e-05 | $-I^{h}_{\text{PI-s V06A-V07A}}$ |
| PI-C V06-V07 (lado k) | PI shunt | 3.2500e-01 | $-I^{h}_{\text{PI-C V06-V07 V06A}}$ |
| RL terra-V06A | RL | 5.4597e-05 | $+I^{h}_{\text{RL terra-V06A}}$ |
| L terra-V06A | L | 1.5080e-06 | $+I^{h}_{\text{L terra-V06A}}$ |
| PI-serie V06-V10 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V06A-V10A}}$ |
| PI-C V06-V10 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V06-V10 V06A}}$ |

### Nó V06B

$$
\begin{aligned}
& 0.596\,v_{\mathrm{V06B}} + 1.522\times 10^{-5}\,v_{\mathrm{V05A}} - 4.359\times 10^{-5}\,v_{\mathrm{V05B}} \\
& + 1.522\times 10^{-5}\,v_{\mathrm{V05C}} - 0.1192\,v_{\mathrm{V06A}} - 0.1192\,v_{\mathrm{V06C}} \\
& + 5.073\times 10^{-6}\,v_{\mathrm{V07A}} - 1.453\times 10^{-5}\,v_{\mathrm{V07B}} + 5.073\times 10^{-6}\,v_{\mathrm{V07C}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V10A}} - 2.906\times 10^{-5}\,v_{\mathrm{V10B}} + 1.015\times 10^{-5}\,v_{\mathrm{V10C}} \\
& = I^{h}_{\text{PI-s V05B-V06B}} - I^{h}_{\text{PI-C V05-V06 V06B}} - I^{h}_{\text{PI-s V06B-V07B}} \\
& \quad - I^{h}_{\text{PI-C V06-V07 V06B}} + I^{h}_{\text{RL terra-V06B}} + I^{h}_{\text{L terra-V06B}} \\
& \quad - I^{h}_{\text{PI-s V06B-V10B}} - I^{h}_{\text{PI-C V06-V10 V06B}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V05-V06 | PI serie | 4.3594e-05 | $+I^{h}_{\text{PI-s V05B-V06B}}$ |
| PI-C V05-V06 (lado m) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V05-V06 V06B}}$ |
| PI-serie V06-V07 | PI serie | 1.4531e-05 | $-I^{h}_{\text{PI-s V06B-V07B}}$ |
| PI-C V06-V07 (lado k) | PI shunt | 3.2500e-01 | $-I^{h}_{\text{PI-C V06-V07 V06B}}$ |
| RL terra-V06B | RL | 5.4597e-05 | $+I^{h}_{\text{RL terra-V06B}}$ |
| L terra-V06B | L | 1.5080e-06 | $+I^{h}_{\text{L terra-V06B}}$ |
| PI-serie V06-V10 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V06B-V10B}}$ |
| PI-C V06-V10 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V06-V10 V06B}}$ |

### Nó V06C

$$
\begin{aligned}
& 0.596\,v_{\mathrm{V06C}} + 1.522\times 10^{-5}\,v_{\mathrm{V05A}} + 1.522\times 10^{-5}\,v_{\mathrm{V05B}} \\
& - 4.359\times 10^{-5}\,v_{\mathrm{V05C}} - 0.1192\,v_{\mathrm{V06A}} - 0.1192\,v_{\mathrm{V06B}} \\
& + 5.073\times 10^{-6}\,v_{\mathrm{V07A}} + 5.073\times 10^{-6}\,v_{\mathrm{V07B}} - 1.453\times 10^{-5}\,v_{\mathrm{V07C}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V10A}} + 1.015\times 10^{-5}\,v_{\mathrm{V10B}} - 2.906\times 10^{-5}\,v_{\mathrm{V10C}} \\
& = I^{h}_{\text{PI-s V05C-V06C}} - I^{h}_{\text{PI-C V05-V06 V06C}} - I^{h}_{\text{PI-s V06C-V07C}} \\
& \quad - I^{h}_{\text{PI-C V06-V07 V06C}} + I^{h}_{\text{RL terra-V06C}} + I^{h}_{\text{L terra-V06C}} \\
& \quad - I^{h}_{\text{PI-s V06C-V10C}} - I^{h}_{\text{PI-C V06-V10 V06C}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V05-V06 | PI serie | 4.3594e-05 | $+I^{h}_{\text{PI-s V05C-V06C}}$ |
| PI-C V05-V06 (lado m) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V05-V06 V06C}}$ |
| PI-serie V06-V07 | PI serie | 1.4531e-05 | $-I^{h}_{\text{PI-s V06C-V07C}}$ |
| PI-C V06-V07 (lado k) | PI shunt | 3.2500e-01 | $-I^{h}_{\text{PI-C V06-V07 V06C}}$ |
| RL terra-V06C | RL | 5.4597e-05 | $+I^{h}_{\text{RL terra-V06C}}$ |
| L terra-V06C | L | 1.5080e-06 | $+I^{h}_{\text{L terra-V06C}}$ |
| PI-serie V06-V10 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V06C-V10C}}$ |
| PI-C V06-V10 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V06-V10 V06C}}$ |

---

## Barra V07

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}-1.453\times 10^{-5} & 5.073\times 10^{-6} & 5.073\times 10^{-6} \\ 5.073\times 10^{-6} & -1.453\times 10^{-5} & 5.073\times 10^{-6} \\ 5.073\times 10^{-6} & 5.073\times 10^{-6} & -1.453\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V07,V06}}\,\begin{bmatrix}v_{\mathrm{V06A}} \\ v_{\mathrm{V06B}} \\ v_{\mathrm{V06C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}1.178 & -0.1084 & -0.1084 \\ -0.1084 & 1.178 & -0.1084 \\ -0.1084 & -0.1084 & 1.178\end{bmatrix}}_{\mathbf{G}_{V07,V07}}\,\begin{bmatrix}v_{\mathrm{V07A}} \\ v_{\mathrm{V07B}} \\ v_{\mathrm{V07C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-4.359\times 10^{-5} & 1.522\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & -4.359\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & 1.522\times 10^{-5} & -4.359\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V07,V08}}\,\begin{bmatrix}v_{\mathrm{V08A}} \\ v_{\mathrm{V08B}} \\ v_{\mathrm{V08C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-4.359\times 10^{-5} & 1.522\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & -4.359\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & 1.522\times 10^{-5} & -4.359\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V07,V13}}\,\begin{bmatrix}v_{\mathrm{V13A}} \\ v_{\mathrm{V13B}} \\ v_{\mathrm{V13C}}\end{bmatrix} \\
& = \mathbf{I}_{V07}(t)
\end{aligned}
$$

onde $\mathbf{I}_{V07}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V07,V06}$ = $\begin{bmatrix}-1.453\times 10^{-5} & 5.073\times 10^{-6} & 5.073\times 10^{-6} \\ 5.073\times 10^{-6} & -1.453\times 10^{-5} & 5.073\times 10^{-6} \\ 5.073\times 10^{-6} & 5.073\times 10^{-6} & -1.453\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V07,V07}$ = $\begin{bmatrix}1.178 & -0.1084 & -0.1084 \\ -0.1084 & 1.178 & -0.1084 \\ -0.1084 & -0.1084 & 1.178\end{bmatrix}$ S
- $\mathbf{G}_{V07,V08}$ = $\begin{bmatrix}-4.359\times 10^{-5} & 1.522\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & -4.359\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & 1.522\times 10^{-5} & -4.359\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V07,V13}$ = $\begin{bmatrix}-4.359\times 10^{-5} & 1.522\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & -4.359\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & 1.522\times 10^{-5} & -4.359\times 10^{-5}\end{bmatrix}$ S

**Equação por fase:**

### Nó V07A

$$
\begin{aligned}
& 1.178\,v_{\mathrm{V07A}} - 1.453\times 10^{-5}\,v_{\mathrm{V06A}} + 5.073\times 10^{-6}\,v_{\mathrm{V06B}} \\
& + 5.073\times 10^{-6}\,v_{\mathrm{V06C}} - 0.1084\,v_{\mathrm{V07B}} - 0.1084\,v_{\mathrm{V07C}} \\
& - 4.359\times 10^{-5}\,v_{\mathrm{V08A}} + 1.522\times 10^{-5}\,v_{\mathrm{V08B}} + 1.522\times 10^{-5}\,v_{\mathrm{V08C}} \\
& - 4.359\times 10^{-5}\,v_{\mathrm{V13A}} + 1.522\times 10^{-5}\,v_{\mathrm{V13B}} + 1.522\times 10^{-5}\,v_{\mathrm{V13C}} \\
& = I^{h}_{\text{PI-s V06A-V07A}} - I^{h}_{\text{PI-C V06-V07 V07A}} + I^{h}_{\text{RL terra-V07A}} \\
& \quad + I^{h}_{\text{C terra-V07A}} - I^{h}_{\text{PI-s V07A-V08A}} - I^{h}_{\text{PI-C V07-V08 V07A}} \\
& \quad + I^{h}_{\text{PI-s V13A-V07A}} - I^{h}_{\text{PI-C V13-V07 V07A}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V06-V07 | PI serie | 1.4531e-05 | $+I^{h}_{\text{PI-s V06A-V07A}}$ |
| PI-C V06-V07 (lado m) | PI shunt | 3.2500e-01 | $-I^{h}_{\text{PI-C V06-V07 V07A}}$ |
| RL terra-V07A | RL | 1.6086e-05 | $+I^{h}_{\text{RL terra-V07A}}$ |
| C terra-V07A | C | 6.3662e-01 | $+I^{h}_{\text{C terra-V07A}}$ |
| PI-serie V07-V08 | PI serie | 4.3594e-05 | $-I^{h}_{\text{PI-s V07A-V08A}}$ |
| PI-C V07-V08 (lado k) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V07-V08 V07A}}$ |
| PI-serie V13-V07 | PI serie | 4.3594e-05 | $+I^{h}_{\text{PI-s V13A-V07A}}$ |
| PI-C V13-V07 (lado m) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V13-V07 V07A}}$ |

### Nó V07B

$$
\begin{aligned}
& 1.178\,v_{\mathrm{V07B}} + 5.073\times 10^{-6}\,v_{\mathrm{V06A}} - 1.453\times 10^{-5}\,v_{\mathrm{V06B}} \\
& + 5.073\times 10^{-6}\,v_{\mathrm{V06C}} - 0.1084\,v_{\mathrm{V07A}} - 0.1084\,v_{\mathrm{V07C}} \\
& + 1.522\times 10^{-5}\,v_{\mathrm{V08A}} - 4.359\times 10^{-5}\,v_{\mathrm{V08B}} + 1.522\times 10^{-5}\,v_{\mathrm{V08C}} \\
& + 1.522\times 10^{-5}\,v_{\mathrm{V13A}} - 4.359\times 10^{-5}\,v_{\mathrm{V13B}} + 1.522\times 10^{-5}\,v_{\mathrm{V13C}} \\
& = I^{h}_{\text{PI-s V06B-V07B}} - I^{h}_{\text{PI-C V06-V07 V07B}} + I^{h}_{\text{RL terra-V07B}} \\
& \quad + I^{h}_{\text{C terra-V07B}} - I^{h}_{\text{PI-s V07B-V08B}} - I^{h}_{\text{PI-C V07-V08 V07B}} \\
& \quad + I^{h}_{\text{PI-s V13B-V07B}} - I^{h}_{\text{PI-C V13-V07 V07B}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V06-V07 | PI serie | 1.4531e-05 | $+I^{h}_{\text{PI-s V06B-V07B}}$ |
| PI-C V06-V07 (lado m) | PI shunt | 3.2500e-01 | $-I^{h}_{\text{PI-C V06-V07 V07B}}$ |
| RL terra-V07B | RL | 1.6086e-05 | $+I^{h}_{\text{RL terra-V07B}}$ |
| C terra-V07B | C | 6.3662e-01 | $+I^{h}_{\text{C terra-V07B}}$ |
| PI-serie V07-V08 | PI serie | 4.3594e-05 | $-I^{h}_{\text{PI-s V07B-V08B}}$ |
| PI-C V07-V08 (lado k) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V07-V08 V07B}}$ |
| PI-serie V13-V07 | PI serie | 4.3594e-05 | $+I^{h}_{\text{PI-s V13B-V07B}}$ |
| PI-C V13-V07 (lado m) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V13-V07 V07B}}$ |

### Nó V07C

$$
\begin{aligned}
& 1.178\,v_{\mathrm{V07C}} + 5.073\times 10^{-6}\,v_{\mathrm{V06A}} + 5.073\times 10^{-6}\,v_{\mathrm{V06B}} \\
& - 1.453\times 10^{-5}\,v_{\mathrm{V06C}} - 0.1084\,v_{\mathrm{V07A}} - 0.1084\,v_{\mathrm{V07B}} \\
& + 1.522\times 10^{-5}\,v_{\mathrm{V08A}} + 1.522\times 10^{-5}\,v_{\mathrm{V08B}} - 4.359\times 10^{-5}\,v_{\mathrm{V08C}} \\
& + 1.522\times 10^{-5}\,v_{\mathrm{V13A}} + 1.522\times 10^{-5}\,v_{\mathrm{V13B}} - 4.359\times 10^{-5}\,v_{\mathrm{V13C}} \\
& = I^{h}_{\text{PI-s V06C-V07C}} - I^{h}_{\text{PI-C V06-V07 V07C}} + I^{h}_{\text{RL terra-V07C}} \\
& \quad + I^{h}_{\text{C terra-V07C}} - I^{h}_{\text{PI-s V07C-V08C}} - I^{h}_{\text{PI-C V07-V08 V07C}} \\
& \quad + I^{h}_{\text{PI-s V13C-V07C}} - I^{h}_{\text{PI-C V13-V07 V07C}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V06-V07 | PI serie | 1.4531e-05 | $+I^{h}_{\text{PI-s V06C-V07C}}$ |
| PI-C V06-V07 (lado m) | PI shunt | 3.2500e-01 | $-I^{h}_{\text{PI-C V06-V07 V07C}}$ |
| RL terra-V07C | RL | 1.6086e-05 | $+I^{h}_{\text{RL terra-V07C}}$ |
| C terra-V07C | C | 6.3662e-01 | $+I^{h}_{\text{C terra-V07C}}$ |
| PI-serie V07-V08 | PI serie | 4.3594e-05 | $-I^{h}_{\text{PI-s V07C-V08C}}$ |
| PI-C V07-V08 (lado k) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V07-V08 V07C}}$ |
| PI-serie V13-V07 | PI serie | 4.3594e-05 | $+I^{h}_{\text{PI-s V13C-V07C}}$ |
| PI-C V13-V07 (lado m) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V13-V07 V07C}}$ |

---

## Barra V08

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}-4.359\times 10^{-5} & 1.522\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & -4.359\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & 1.522\times 10^{-5} & -4.359\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V08,V07}}\,\begin{bmatrix}v_{\mathrm{V07A}} \\ v_{\mathrm{V07B}} \\ v_{\mathrm{V07C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}0.2709 & -0.05419 & -0.05419 \\ -0.05419 & 0.2709 & -0.05419 \\ -0.05419 & -0.05419 & 0.2709\end{bmatrix}}_{\mathbf{G}_{V08,V08}}\,\begin{bmatrix}v_{\mathrm{V08A}} \\ v_{\mathrm{V08B}} \\ v_{\mathrm{V08C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V08,V09}}\,\begin{bmatrix}v_{\mathrm{V09A}} \\ v_{\mathrm{V09B}} \\ v_{\mathrm{V09C}}\end{bmatrix} \\
& = \mathbf{I}_{V08}(t)
\end{aligned}
$$

onde $\mathbf{I}_{V08}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V08,V07}$ = $\begin{bmatrix}-4.359\times 10^{-5} & 1.522\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & -4.359\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & 1.522\times 10^{-5} & -4.359\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V08,V08}$ = $\begin{bmatrix}0.2709 & -0.05419 & -0.05419 \\ -0.05419 & 0.2709 & -0.05419 \\ -0.05419 & -0.05419 & 0.2709\end{bmatrix}$ S
- $\mathbf{G}_{V08,V09}$ = $\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}$ S

**Equação por fase:**

### Nó V08A

$$
\begin{aligned}
& 0.2709\,v_{\mathrm{V08A}} - 4.359\times 10^{-5}\,v_{\mathrm{V07A}} + 1.522\times 10^{-5}\,v_{\mathrm{V07B}} \\
& + 1.522\times 10^{-5}\,v_{\mathrm{V07C}} - 0.05419\,v_{\mathrm{V08B}} - 0.05419\,v_{\mathrm{V08C}} \\
& - 2.906\times 10^{-5}\,v_{\mathrm{V09A}} + 1.015\times 10^{-5}\,v_{\mathrm{V09B}} + 1.015\times 10^{-5}\,v_{\mathrm{V09C}} \\
& = I^{h}_{\text{PI-s V07A-V08A}} - I^{h}_{\text{PI-C V07-V08 V08A}} - I^{h}_{\text{PI-s V08A-V09A}} \\
& \quad - I^{h}_{\text{PI-C V08-V09 V08A}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V07-V08 | PI serie | 4.3594e-05 | $+I^{h}_{\text{PI-s V07A-V08A}}$ |
| PI-C V07-V08 (lado m) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V07-V08 V08A}}$ |
| PI-serie V08-V09 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V08A-V09A}}$ |
| PI-C V08-V09 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V08-V09 V08A}}$ |

### Nó V08B

$$
\begin{aligned}
& 0.2709\,v_{\mathrm{V08B}} + 1.522\times 10^{-5}\,v_{\mathrm{V07A}} - 4.359\times 10^{-5}\,v_{\mathrm{V07B}} \\
& + 1.522\times 10^{-5}\,v_{\mathrm{V07C}} - 0.05419\,v_{\mathrm{V08A}} - 0.05419\,v_{\mathrm{V08C}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V09A}} - 2.906\times 10^{-5}\,v_{\mathrm{V09B}} + 1.015\times 10^{-5}\,v_{\mathrm{V09C}} \\
& = I^{h}_{\text{PI-s V07B-V08B}} - I^{h}_{\text{PI-C V07-V08 V08B}} - I^{h}_{\text{PI-s V08B-V09B}} \\
& \quad - I^{h}_{\text{PI-C V08-V09 V08B}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V07-V08 | PI serie | 4.3594e-05 | $+I^{h}_{\text{PI-s V07B-V08B}}$ |
| PI-C V07-V08 (lado m) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V07-V08 V08B}}$ |
| PI-serie V08-V09 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V08B-V09B}}$ |
| PI-C V08-V09 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V08-V09 V08B}}$ |

### Nó V08C

$$
\begin{aligned}
& 0.2709\,v_{\mathrm{V08C}} + 1.522\times 10^{-5}\,v_{\mathrm{V07A}} + 1.522\times 10^{-5}\,v_{\mathrm{V07B}} \\
& - 4.359\times 10^{-5}\,v_{\mathrm{V07C}} - 0.05419\,v_{\mathrm{V08A}} - 0.05419\,v_{\mathrm{V08B}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V09A}} + 1.015\times 10^{-5}\,v_{\mathrm{V09B}} - 2.906\times 10^{-5}\,v_{\mathrm{V09C}} \\
& = I^{h}_{\text{PI-s V07C-V08C}} - I^{h}_{\text{PI-C V07-V08 V08C}} - I^{h}_{\text{PI-s V08C-V09C}} \\
& \quad - I^{h}_{\text{PI-C V08-V09 V08C}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V07-V08 | PI serie | 4.3594e-05 | $+I^{h}_{\text{PI-s V07C-V08C}}$ |
| PI-C V07-V08 (lado m) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V07-V08 V08C}}$ |
| PI-serie V08-V09 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V08C-V09C}}$ |
| PI-C V08-V09 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V08-V09 V08C}}$ |

---

## Barra V09

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}-0.001741 & 0.001741 & 0 \\ 0 & -0.001741 & 0.001741 \\ 0.001741 & 0 & -0.001741\end{bmatrix}}_{\mathbf{G}_{V09,V03}}\,\begin{bmatrix}v_{\mathrm{V03A}} \\ v_{\mathrm{V03B}} \\ v_{\mathrm{V03C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V09,V08}}\,\begin{bmatrix}v_{\mathrm{V08A}} \\ v_{\mathrm{V08B}} \\ v_{\mathrm{V08C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}0.3793 & -0.07585 & -0.07585 \\ -0.07585 & 0.3793 & -0.07585 \\ -0.07585 & -0.07585 & 0.3793\end{bmatrix}}_{\mathbf{G}_{V09,V09}}\,\begin{bmatrix}v_{\mathrm{V09A}} \\ v_{\mathrm{V09B}} \\ v_{\mathrm{V09C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.180\times 10^{-5} & 7.610\times 10^{-6} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & -2.180\times 10^{-5} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & 7.610\times 10^{-6} & -2.180\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V09,V14}}\,\begin{bmatrix}v_{\mathrm{V14A}} \\ v_{\mathrm{V14B}} \\ v_{\mathrm{V14C}}\end{bmatrix} \\
& = \mathbf{I}_{V09}(t)
\end{aligned}
$$

onde $\mathbf{I}_{V09}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V09,V03}$ = $\begin{bmatrix}-0.001741 & 0.001741 & 0 \\ 0 & -0.001741 & 0.001741 \\ 0.001741 & 0 & -0.001741\end{bmatrix}$ S
- $\mathbf{G}_{V09,V08}$ = $\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V09,V09}$ = $\begin{bmatrix}0.3793 & -0.07585 & -0.07585 \\ -0.07585 & 0.3793 & -0.07585 \\ -0.07585 & -0.07585 & 0.3793\end{bmatrix}$ S
- $\mathbf{G}_{V09,V14}$ = $\begin{bmatrix}-2.180\times 10^{-5} & 7.610\times 10^{-6} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & -2.180\times 10^{-5} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & 7.610\times 10^{-6} & -2.180\times 10^{-5}\end{bmatrix}$ S

**Equação por fase:**

### Nó V09A

$$
\begin{aligned}
& 0.3793\,v_{\mathrm{V09A}} - 0.001741\,v_{\mathrm{V03A}} + 0.001741\,v_{\mathrm{V03B}} \\
& - 2.906\times 10^{-5}\,v_{\mathrm{V08A}} + 1.015\times 10^{-5}\,v_{\mathrm{V08B}} + 1.015\times 10^{-5}\,v_{\mathrm{V08C}} \\
& - 0.07585\,v_{\mathrm{V09B}} - 0.07585\,v_{\mathrm{V09C}} - 2.180\times 10^{-5}\,v_{\mathrm{V14A}} \\
& + 7.610\times 10^{-6}\,v_{\mathrm{V14B}} + 7.610\times 10^{-6}\,v_{\mathrm{V14C}} \\
& = I^{h}_{\text{PI-s V14A-V09A}} - I^{h}_{\text{PI-C V14-V09 V09A}} + I^{h}_{\text{PI-s V08A-V09A}} \\
& \quad - I^{h}_{\text{PI-C V08-V09 V09A}} + I^{h}_{\text{Trafo X0005B w2}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V14-V09 | PI serie | 2.1797e-05 | $+I^{h}_{\text{PI-s V14A-V09A}}$ |
| PI-C V14-V09 (lado m) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V14-V09 V09A}}$ |
| PI-serie V08-V09 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V08A-V09A}}$ |
| PI-C V08-V09 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V08-V09 V09A}}$ |
| Trafo X0005B | Trafo | 1.2063e-04 | $+I^{h}_{\text{Trafo X0005B w2}}$ |

### Nó V09B

$$
\begin{aligned}
& 0.3793\,v_{\mathrm{V09B}} - 0.001741\,v_{\mathrm{V03B}} + 0.001741\,v_{\mathrm{V03C}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V08A}} - 2.906\times 10^{-5}\,v_{\mathrm{V08B}} + 1.015\times 10^{-5}\,v_{\mathrm{V08C}} \\
& - 0.07585\,v_{\mathrm{V09A}} - 0.07585\,v_{\mathrm{V09C}} + 7.610\times 10^{-6}\,v_{\mathrm{V14A}} \\
& - 2.180\times 10^{-5}\,v_{\mathrm{V14B}} + 7.610\times 10^{-6}\,v_{\mathrm{V14C}} \\
& = I^{h}_{\text{PI-s V14B-V09B}} - I^{h}_{\text{PI-C V14-V09 V09B}} + I^{h}_{\text{PI-s V08B-V09B}} \\
& \quad - I^{h}_{\text{PI-C V08-V09 V09B}} + I^{h}_{\text{Trafo X0005C w2}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V14-V09 | PI serie | 2.1797e-05 | $+I^{h}_{\text{PI-s V14B-V09B}}$ |
| PI-C V14-V09 (lado m) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V14-V09 V09B}}$ |
| PI-serie V08-V09 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V08B-V09B}}$ |
| PI-C V08-V09 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V08-V09 V09B}}$ |
| Trafo X0005C | Trafo | 1.2063e-04 | $+I^{h}_{\text{Trafo X0005C w2}}$ |

### Nó V09C

$$
\begin{aligned}
& 0.3793\,v_{\mathrm{V09C}} + 0.001741\,v_{\mathrm{V03A}} - 0.001741\,v_{\mathrm{V03C}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V08A}} + 1.015\times 10^{-5}\,v_{\mathrm{V08B}} - 2.906\times 10^{-5}\,v_{\mathrm{V08C}} \\
& - 0.07585\,v_{\mathrm{V09A}} - 0.07585\,v_{\mathrm{V09B}} + 7.610\times 10^{-6}\,v_{\mathrm{V14A}} \\
& + 7.610\times 10^{-6}\,v_{\mathrm{V14B}} - 2.180\times 10^{-5}\,v_{\mathrm{V14C}} \\
& = I^{h}_{\text{PI-s V14C-V09C}} - I^{h}_{\text{PI-C V14-V09 V09C}} + I^{h}_{\text{PI-s V08C-V09C}} \\
& \quad - I^{h}_{\text{PI-C V08-V09 V09C}} + I^{h}_{\text{Trafo X0005A w2}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V14-V09 | PI serie | 2.1797e-05 | $+I^{h}_{\text{PI-s V14C-V09C}}$ |
| PI-C V14-V09 (lado m) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V14-V09 V09C}}$ |
| PI-serie V08-V09 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V08C-V09C}}$ |
| PI-C V08-V09 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V08-V09 V09C}}$ |
| Trafo X0005A | Trafo | 1.2063e-04 | $+I^{h}_{\text{Trafo X0005A w2}}$ |

---

## Barra V10

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V10,V05}}\,\begin{bmatrix}v_{\mathrm{V05A}} \\ v_{\mathrm{V05B}} \\ v_{\mathrm{V05C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V10,V06}}\,\begin{bmatrix}v_{\mathrm{V06A}} \\ v_{\mathrm{V06B}} \\ v_{\mathrm{V06C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}0.7585 & -0.1517 & -0.1517 \\ -0.1517 & 0.7585 & -0.1517 \\ -0.1517 & -0.1517 & 0.7585\end{bmatrix}}_{\mathbf{G}_{V10,V10}}\,\begin{bmatrix}v_{\mathrm{V10A}} \\ v_{\mathrm{V10B}} \\ v_{\mathrm{V10C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.180\times 10^{-5} & 7.610\times 10^{-6} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & -2.180\times 10^{-5} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & 7.610\times 10^{-6} & -2.180\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V10,V11}}\,\begin{bmatrix}v_{\mathrm{V11A}} \\ v_{\mathrm{V11B}} \\ v_{\mathrm{V11C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.180\times 10^{-5} & 7.610\times 10^{-6} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & -2.180\times 10^{-5} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & 7.610\times 10^{-6} & -2.180\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V10,V13}}\,\begin{bmatrix}v_{\mathrm{V13A}} \\ v_{\mathrm{V13B}} \\ v_{\mathrm{V13C}}\end{bmatrix} \\
& = \mathbf{I}_{V10}(t)
\end{aligned}
$$

onde $\mathbf{I}_{V10}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V10,V05}$ = $\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V10,V06}$ = $\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V10,V10}$ = $\begin{bmatrix}0.7585 & -0.1517 & -0.1517 \\ -0.1517 & 0.7585 & -0.1517 \\ -0.1517 & -0.1517 & 0.7585\end{bmatrix}$ S
- $\mathbf{G}_{V10,V11}$ = $\begin{bmatrix}-2.180\times 10^{-5} & 7.610\times 10^{-6} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & -2.180\times 10^{-5} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & 7.610\times 10^{-6} & -2.180\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V10,V13}$ = $\begin{bmatrix}-2.180\times 10^{-5} & 7.610\times 10^{-6} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & -2.180\times 10^{-5} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & 7.610\times 10^{-6} & -2.180\times 10^{-5}\end{bmatrix}$ S

**Equação por fase:**

### Nó V10A

$$
\begin{aligned}
& 0.7585\,v_{\mathrm{V10A}} - 2.906\times 10^{-5}\,v_{\mathrm{V05A}} + 1.015\times 10^{-5}\,v_{\mathrm{V05B}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V05C}} - 2.906\times 10^{-5}\,v_{\mathrm{V06A}} + 1.015\times 10^{-5}\,v_{\mathrm{V06B}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V06C}} - 0.1517\,v_{\mathrm{V10B}} - 0.1517\,v_{\mathrm{V10C}} \\
& - 2.180\times 10^{-5}\,v_{\mathrm{V11A}} + 7.610\times 10^{-6}\,v_{\mathrm{V11B}} + 7.610\times 10^{-6}\,v_{\mathrm{V11C}} \\
& - 2.180\times 10^{-5}\,v_{\mathrm{V13A}} + 7.610\times 10^{-6}\,v_{\mathrm{V13B}} + 7.610\times 10^{-6}\,v_{\mathrm{V13C}} \\
& = I^{h}_{\text{PI-s V05A-V10A}} - I^{h}_{\text{PI-C V05-V10 V10A}} + I^{h}_{\text{RL terra-V10A}} \\
& \quad + I^{h}_{\text{PI-s V06A-V10A}} - I^{h}_{\text{PI-C V06-V10 V10A}} - I^{h}_{\text{PI-s V10A-V13A}} \\
& \quad - I^{h}_{\text{PI-C V10-V13 V10A}} + I^{h}_{\text{PI-s V11A-V10A}} - I^{h}_{\text{PI-C V11-V10 V10A}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V05-V10 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V05A-V10A}}$ |
| PI-C V05-V10 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V05-V10 V10A}}$ |
| RL terra-V10A | RL | 1.7223e-05 | $+I^{h}_{\text{RL terra-V10A}}$ |
| PI-serie V06-V10 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V06A-V10A}}$ |
| PI-C V06-V10 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V06-V10 V10A}}$ |
| PI-serie V10-V13 | PI serie | 2.1797e-05 | $-I^{h}_{\text{PI-s V10A-V13A}}$ |
| PI-C V10-V13 (lado k) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V10-V13 V10A}}$ |
| PI-serie V11-V10 | PI serie | 2.1797e-05 | $+I^{h}_{\text{PI-s V11A-V10A}}$ |
| PI-C V11-V10 (lado m) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V11-V10 V10A}}$ |

### Nó V10B

$$
\begin{aligned}
& 0.7585\,v_{\mathrm{V10B}} + 1.015\times 10^{-5}\,v_{\mathrm{V05A}} - 2.906\times 10^{-5}\,v_{\mathrm{V05B}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V05C}} + 1.015\times 10^{-5}\,v_{\mathrm{V06A}} - 2.906\times 10^{-5}\,v_{\mathrm{V06B}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V06C}} - 0.1517\,v_{\mathrm{V10A}} - 0.1517\,v_{\mathrm{V10C}} \\
& + 7.610\times 10^{-6}\,v_{\mathrm{V11A}} - 2.180\times 10^{-5}\,v_{\mathrm{V11B}} + 7.610\times 10^{-6}\,v_{\mathrm{V11C}} \\
& + 7.610\times 10^{-6}\,v_{\mathrm{V13A}} - 2.180\times 10^{-5}\,v_{\mathrm{V13B}} + 7.610\times 10^{-6}\,v_{\mathrm{V13C}} \\
& = I^{h}_{\text{PI-s V05B-V10B}} - I^{h}_{\text{PI-C V05-V10 V10B}} + I^{h}_{\text{RL terra-V10B}} \\
& \quad + I^{h}_{\text{PI-s V06B-V10B}} - I^{h}_{\text{PI-C V06-V10 V10B}} - I^{h}_{\text{PI-s V10B-V13B}} \\
& \quad - I^{h}_{\text{PI-C V10-V13 V10B}} + I^{h}_{\text{PI-s V11B-V10B}} - I^{h}_{\text{PI-C V11-V10 V10B}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V05-V10 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V05B-V10B}}$ |
| PI-C V05-V10 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V05-V10 V10B}}$ |
| RL terra-V10B | RL | 1.7223e-05 | $+I^{h}_{\text{RL terra-V10B}}$ |
| PI-serie V06-V10 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V06B-V10B}}$ |
| PI-C V06-V10 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V06-V10 V10B}}$ |
| PI-serie V10-V13 | PI serie | 2.1797e-05 | $-I^{h}_{\text{PI-s V10B-V13B}}$ |
| PI-C V10-V13 (lado k) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V10-V13 V10B}}$ |
| PI-serie V11-V10 | PI serie | 2.1797e-05 | $+I^{h}_{\text{PI-s V11B-V10B}}$ |
| PI-C V11-V10 (lado m) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V11-V10 V10B}}$ |

### Nó V10C

$$
\begin{aligned}
& 0.7585\,v_{\mathrm{V10C}} + 1.015\times 10^{-5}\,v_{\mathrm{V05A}} + 1.015\times 10^{-5}\,v_{\mathrm{V05B}} \\
& - 2.906\times 10^{-5}\,v_{\mathrm{V05C}} + 1.015\times 10^{-5}\,v_{\mathrm{V06A}} + 1.015\times 10^{-5}\,v_{\mathrm{V06B}} \\
& - 2.906\times 10^{-5}\,v_{\mathrm{V06C}} - 0.1517\,v_{\mathrm{V10A}} - 0.1517\,v_{\mathrm{V10B}} \\
& + 7.610\times 10^{-6}\,v_{\mathrm{V11A}} + 7.610\times 10^{-6}\,v_{\mathrm{V11B}} - 2.180\times 10^{-5}\,v_{\mathrm{V11C}} \\
& + 7.610\times 10^{-6}\,v_{\mathrm{V13A}} + 7.610\times 10^{-6}\,v_{\mathrm{V13B}} - 2.180\times 10^{-5}\,v_{\mathrm{V13C}} \\
& = I^{h}_{\text{PI-s V05C-V10C}} - I^{h}_{\text{PI-C V05-V10 V10C}} + I^{h}_{\text{RL terra-V10C}} \\
& \quad + I^{h}_{\text{PI-s V06C-V10C}} - I^{h}_{\text{PI-C V06-V10 V10C}} - I^{h}_{\text{PI-s V10C-V13C}} \\
& \quad - I^{h}_{\text{PI-C V10-V13 V10C}} + I^{h}_{\text{PI-s V11C-V10C}} - I^{h}_{\text{PI-C V11-V10 V10C}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V05-V10 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V05C-V10C}}$ |
| PI-C V05-V10 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V05-V10 V10C}}$ |
| RL terra-V10C | RL | 1.7223e-05 | $+I^{h}_{\text{RL terra-V10C}}$ |
| PI-serie V06-V10 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V06C-V10C}}$ |
| PI-C V06-V10 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V06-V10 V10C}}$ |
| PI-serie V10-V13 | PI serie | 2.1797e-05 | $-I^{h}_{\text{PI-s V10C-V13C}}$ |
| PI-C V10-V13 (lado k) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V10-V13 V10C}}$ |
| PI-serie V11-V10 | PI serie | 2.1797e-05 | $+I^{h}_{\text{PI-s V11C-V10C}}$ |
| PI-C V11-V10 (lado m) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V11-V10 V10C}}$ |

---

## Barra V11

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}-0.001632 & 0.001632 & 0 \\ 0 & -0.001632 & 0.001632 \\ 0.001632 & 0 & -0.001632\end{bmatrix}}_{\mathbf{G}_{V11,V02}}\,\begin{bmatrix}v_{\mathrm{V02A}} \\ v_{\mathrm{V02B}} \\ v_{\mathrm{V02C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.180\times 10^{-5} & 7.610\times 10^{-6} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & -2.180\times 10^{-5} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & 7.610\times 10^{-6} & -2.180\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V11,V10}}\,\begin{bmatrix}v_{\mathrm{V10A}} \\ v_{\mathrm{V10B}} \\ v_{\mathrm{V10C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}0.3793 & -0.07585 & -0.07585 \\ -0.07585 & 0.3793 & -0.07585 \\ -0.07585 & -0.07585 & 0.3793\end{bmatrix}}_{\mathbf{G}_{V11,V11}}\,\begin{bmatrix}v_{\mathrm{V11A}} \\ v_{\mathrm{V11B}} \\ v_{\mathrm{V11C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V11,V12}}\,\begin{bmatrix}v_{\mathrm{V12A}} \\ v_{\mathrm{V12B}} \\ v_{\mathrm{V12C}}\end{bmatrix} \\
& = \mathbf{I}_{V11}(t)
\end{aligned}
$$

onde $\mathbf{I}_{V11}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V11,V02}$ = $\begin{bmatrix}-0.001632 & 0.001632 & 0 \\ 0 & -0.001632 & 0.001632 \\ 0.001632 & 0 & -0.001632\end{bmatrix}$ S
- $\mathbf{G}_{V11,V10}$ = $\begin{bmatrix}-2.180\times 10^{-5} & 7.610\times 10^{-6} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & -2.180\times 10^{-5} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & 7.610\times 10^{-6} & -2.180\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V11,V11}$ = $\begin{bmatrix}0.3793 & -0.07585 & -0.07585 \\ -0.07585 & 0.3793 & -0.07585 \\ -0.07585 & -0.07585 & 0.3793\end{bmatrix}$ S
- $\mathbf{G}_{V11,V12}$ = $\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}$ S

**Equação por fase:**

### Nó V11A

$$
\begin{aligned}
& 0.3793\,v_{\mathrm{V11A}} - 0.001632\,v_{\mathrm{V02A}} + 0.001632\,v_{\mathrm{V02B}} \\
& - 2.180\times 10^{-5}\,v_{\mathrm{V10A}} + 7.610\times 10^{-6}\,v_{\mathrm{V10B}} + 7.610\times 10^{-6}\,v_{\mathrm{V10C}} \\
& - 0.07585\,v_{\mathrm{V11B}} - 0.07585\,v_{\mathrm{V11C}} - 2.906\times 10^{-5}\,v_{\mathrm{V12A}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V12B}} + 1.015\times 10^{-5}\,v_{\mathrm{V12C}} \\
& = -I^{h}_{\text{PI-s V11A-V10A}} - I^{h}_{\text{PI-C V11-V10 V11A}} - I^{h}_{\text{PI-s V11A-V12A}} \\
& \quad - I^{h}_{\text{PI-C V11-V12 V11A}} + I^{h}_{\text{Trafo X0002B w2}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V11-V10 | PI serie | 2.1797e-05 | $-I^{h}_{\text{PI-s V11A-V10A}}$ |
| PI-C V11-V10 (lado k) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V11-V10 V11A}}$ |
| PI-serie V11-V12 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V11A-V12A}}$ |
| PI-C V11-V12 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V11-V12 V11A}}$ |
| Trafo X0002B | Trafo | 1.1309e-04 | $+I^{h}_{\text{Trafo X0002B w2}}$ |

### Nó V11B

$$
\begin{aligned}
& 0.3793\,v_{\mathrm{V11B}} - 0.001632\,v_{\mathrm{V02B}} + 0.001632\,v_{\mathrm{V02C}} \\
& + 7.610\times 10^{-6}\,v_{\mathrm{V10A}} - 2.180\times 10^{-5}\,v_{\mathrm{V10B}} + 7.610\times 10^{-6}\,v_{\mathrm{V10C}} \\
& - 0.07585\,v_{\mathrm{V11A}} - 0.07585\,v_{\mathrm{V11C}} + 1.015\times 10^{-5}\,v_{\mathrm{V12A}} \\
& - 2.906\times 10^{-5}\,v_{\mathrm{V12B}} + 1.015\times 10^{-5}\,v_{\mathrm{V12C}} \\
& = -I^{h}_{\text{PI-s V11B-V10B}} - I^{h}_{\text{PI-C V11-V10 V11B}} - I^{h}_{\text{PI-s V11B-V12B}} \\
& \quad - I^{h}_{\text{PI-C V11-V12 V11B}} + I^{h}_{\text{Trafo X0002C w2}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V11-V10 | PI serie | 2.1797e-05 | $-I^{h}_{\text{PI-s V11B-V10B}}$ |
| PI-C V11-V10 (lado k) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V11-V10 V11B}}$ |
| PI-serie V11-V12 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V11B-V12B}}$ |
| PI-C V11-V12 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V11-V12 V11B}}$ |
| Trafo X0002C | Trafo | 1.1309e-04 | $+I^{h}_{\text{Trafo X0002C w2}}$ |

### Nó V11C

$$
\begin{aligned}
& 0.3793\,v_{\mathrm{V11C}} + 0.001632\,v_{\mathrm{V02A}} - 0.001632\,v_{\mathrm{V02C}} \\
& + 7.610\times 10^{-6}\,v_{\mathrm{V10A}} + 7.610\times 10^{-6}\,v_{\mathrm{V10B}} - 2.180\times 10^{-5}\,v_{\mathrm{V10C}} \\
& - 0.07585\,v_{\mathrm{V11A}} - 0.07585\,v_{\mathrm{V11B}} + 1.015\times 10^{-5}\,v_{\mathrm{V12A}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V12B}} - 2.906\times 10^{-5}\,v_{\mathrm{V12C}} \\
& = -I^{h}_{\text{PI-s V11C-V10C}} - I^{h}_{\text{PI-C V11-V10 V11C}} - I^{h}_{\text{PI-s V11C-V12C}} \\
& \quad - I^{h}_{\text{PI-C V11-V12 V11C}} + I^{h}_{\text{Trafo X0002A w2}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V11-V10 | PI serie | 2.1797e-05 | $-I^{h}_{\text{PI-s V11C-V10C}}$ |
| PI-C V11-V10 (lado k) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V11-V10 V11C}}$ |
| PI-serie V11-V12 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V11C-V12C}}$ |
| PI-C V11-V12 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V11-V12 V11C}}$ |
| Trafo X0002A | Trafo | 1.1309e-04 | $+I^{h}_{\text{Trafo X0002A w2}}$ |

---

## Barra V12

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V12,V11}}\,\begin{bmatrix}v_{\mathrm{V11A}} \\ v_{\mathrm{V11B}} \\ v_{\mathrm{V11C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}0.3251 & -0.06502 & -0.06502 \\ -0.06502 & 0.3251 & -0.06502 \\ -0.06502 & -0.06502 & 0.3251\end{bmatrix}}_{\mathbf{G}_{V12,V12}}\,\begin{bmatrix}v_{\mathrm{V12A}} \\ v_{\mathrm{V12B}} \\ v_{\mathrm{V12C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V12,V13}}\,\begin{bmatrix}v_{\mathrm{V13A}} \\ v_{\mathrm{V13B}} \\ v_{\mathrm{V13C}}\end{bmatrix} \\
& = \mathbf{I}_{V12}(t)
\end{aligned}
$$

onde $\mathbf{I}_{V12}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V12,V11}$ = $\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V12,V12}$ = $\begin{bmatrix}0.3251 & -0.06502 & -0.06502 \\ -0.06502 & 0.3251 & -0.06502 \\ -0.06502 & -0.06502 & 0.3251\end{bmatrix}$ S
- $\mathbf{G}_{V12,V13}$ = $\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}$ S

**Equação por fase:**

### Nó V12A

$$
\begin{aligned}
& 0.3251\,v_{\mathrm{V12A}} - 2.906\times 10^{-5}\,v_{\mathrm{V11A}} + 1.015\times 10^{-5}\,v_{\mathrm{V11B}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V11C}} - 0.06502\,v_{\mathrm{V12B}} - 0.06502\,v_{\mathrm{V12C}} \\
& - 2.906\times 10^{-5}\,v_{\mathrm{V13A}} + 1.015\times 10^{-5}\,v_{\mathrm{V13B}} + 1.015\times 10^{-5}\,v_{\mathrm{V13C}} \\
& = -I^{h}_{\text{PI-s V12A-V13A}} - I^{h}_{\text{PI-C V12-V13 V12A}} + I^{h}_{\text{RL terra-V12A}} \\
& \quad + I^{h}_{\text{PI-s V11A-V12A}} - I^{h}_{\text{PI-C V11-V12 V12A}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V12-V13 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V12A-V13A}}$ |
| PI-C V12-V13 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V12-V13 V12A}}$ |
| RL terra-V12A | RL | 4.8049e-05 | $+I^{h}_{\text{RL terra-V12A}}$ |
| PI-serie V11-V12 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V11A-V12A}}$ |
| PI-C V11-V12 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V11-V12 V12A}}$ |

### Nó V12B

$$
\begin{aligned}
& 0.3251\,v_{\mathrm{V12B}} + 1.015\times 10^{-5}\,v_{\mathrm{V11A}} - 2.906\times 10^{-5}\,v_{\mathrm{V11B}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V11C}} - 0.06502\,v_{\mathrm{V12A}} - 0.06502\,v_{\mathrm{V12C}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V13A}} - 2.906\times 10^{-5}\,v_{\mathrm{V13B}} + 1.015\times 10^{-5}\,v_{\mathrm{V13C}} \\
& = -I^{h}_{\text{PI-s V12B-V13B}} - I^{h}_{\text{PI-C V12-V13 V12B}} + I^{h}_{\text{RL terra-V12B}} \\
& \quad + I^{h}_{\text{PI-s V11B-V12B}} - I^{h}_{\text{PI-C V11-V12 V12B}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V12-V13 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V12B-V13B}}$ |
| PI-C V12-V13 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V12-V13 V12B}}$ |
| RL terra-V12B | RL | 4.8049e-05 | $+I^{h}_{\text{RL terra-V12B}}$ |
| PI-serie V11-V12 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V11B-V12B}}$ |
| PI-C V11-V12 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V11-V12 V12B}}$ |

### Nó V12C

$$
\begin{aligned}
& 0.3251\,v_{\mathrm{V12C}} + 1.015\times 10^{-5}\,v_{\mathrm{V11A}} + 1.015\times 10^{-5}\,v_{\mathrm{V11B}} \\
& - 2.906\times 10^{-5}\,v_{\mathrm{V11C}} - 0.06502\,v_{\mathrm{V12A}} - 0.06502\,v_{\mathrm{V12B}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V13A}} + 1.015\times 10^{-5}\,v_{\mathrm{V13B}} - 2.906\times 10^{-5}\,v_{\mathrm{V13C}} \\
& = -I^{h}_{\text{PI-s V12C-V13C}} - I^{h}_{\text{PI-C V12-V13 V12C}} + I^{h}_{\text{RL terra-V12C}} \\
& \quad + I^{h}_{\text{PI-s V11C-V12C}} - I^{h}_{\text{PI-C V11-V12 V12C}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V12-V13 | PI serie | 2.9062e-05 | $-I^{h}_{\text{PI-s V12C-V13C}}$ |
| PI-C V12-V13 (lado k) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V12-V13 V12C}}$ |
| RL terra-V12C | RL | 4.8049e-05 | $+I^{h}_{\text{RL terra-V12C}}$ |
| PI-serie V11-V12 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V11C-V12C}}$ |
| PI-C V11-V12 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V11-V12 V12C}}$ |

---

## Barra V13

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}-4.359\times 10^{-5} & 1.522\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & -4.359\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & 1.522\times 10^{-5} & -4.359\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V13,V07}}\,\begin{bmatrix}v_{\mathrm{V07A}} \\ v_{\mathrm{V07B}} \\ v_{\mathrm{V07C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.180\times 10^{-5} & 7.610\times 10^{-6} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & -2.180\times 10^{-5} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & 7.610\times 10^{-6} & -2.180\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V13,V10}}\,\begin{bmatrix}v_{\mathrm{V10A}} \\ v_{\mathrm{V10B}} \\ v_{\mathrm{V10C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V13,V12}}\,\begin{bmatrix}v_{\mathrm{V12A}} \\ v_{\mathrm{V12B}} \\ v_{\mathrm{V12C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}0.7585 & -0.1517 & -0.1517 \\ -0.1517 & 0.7585 & -0.1517 \\ -0.1517 & -0.1517 & 0.7585\end{bmatrix}}_{\mathbf{G}_{V13,V13}}\,\begin{bmatrix}v_{\mathrm{V13A}} \\ v_{\mathrm{V13B}} \\ v_{\mathrm{V13C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-1.744\times 10^{-5} & 6.088\times 10^{-6} & 6.088\times 10^{-6} \\ 6.088\times 10^{-6} & -1.744\times 10^{-5} & 6.088\times 10^{-6} \\ 6.088\times 10^{-6} & 6.088\times 10^{-6} & -1.744\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V13,V14}}\,\begin{bmatrix}v_{\mathrm{V14A}} \\ v_{\mathrm{V14B}} \\ v_{\mathrm{V14C}}\end{bmatrix} \\
& = \mathbf{I}_{V13}(t)
\end{aligned}
$$

onde $\mathbf{I}_{V13}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V13,V07}$ = $\begin{bmatrix}-4.359\times 10^{-5} & 1.522\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & -4.359\times 10^{-5} & 1.522\times 10^{-5} \\ 1.522\times 10^{-5} & 1.522\times 10^{-5} & -4.359\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V13,V10}$ = $\begin{bmatrix}-2.180\times 10^{-5} & 7.610\times 10^{-6} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & -2.180\times 10^{-5} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & 7.610\times 10^{-6} & -2.180\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V13,V12}$ = $\begin{bmatrix}-2.906\times 10^{-5} & 1.015\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & -2.906\times 10^{-5} & 1.015\times 10^{-5} \\ 1.015\times 10^{-5} & 1.015\times 10^{-5} & -2.906\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V13,V13}$ = $\begin{bmatrix}0.7585 & -0.1517 & -0.1517 \\ -0.1517 & 0.7585 & -0.1517 \\ -0.1517 & -0.1517 & 0.7585\end{bmatrix}$ S
- $\mathbf{G}_{V13,V14}$ = $\begin{bmatrix}-1.744\times 10^{-5} & 6.088\times 10^{-6} & 6.088\times 10^{-6} \\ 6.088\times 10^{-6} & -1.744\times 10^{-5} & 6.088\times 10^{-6} \\ 6.088\times 10^{-6} & 6.088\times 10^{-6} & -1.744\times 10^{-5}\end{bmatrix}$ S

**Equação por fase:**

### Nó V13A

$$
\begin{aligned}
& 0.7585\,v_{\mathrm{V13A}} - 4.359\times 10^{-5}\,v_{\mathrm{V07A}} + 1.522\times 10^{-5}\,v_{\mathrm{V07B}} \\
& + 1.522\times 10^{-5}\,v_{\mathrm{V07C}} - 2.180\times 10^{-5}\,v_{\mathrm{V10A}} + 7.610\times 10^{-6}\,v_{\mathrm{V10B}} \\
& + 7.610\times 10^{-6}\,v_{\mathrm{V10C}} - 2.906\times 10^{-5}\,v_{\mathrm{V12A}} + 1.015\times 10^{-5}\,v_{\mathrm{V12B}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V12C}} - 0.1517\,v_{\mathrm{V13B}} - 0.1517\,v_{\mathrm{V13C}} \\
& - 1.744\times 10^{-5}\,v_{\mathrm{V14A}} + 6.088\times 10^{-6}\,v_{\mathrm{V14B}} + 6.088\times 10^{-6}\,v_{\mathrm{V14C}} \\
& = I^{h}_{\text{PI-s V12A-V13A}} - I^{h}_{\text{PI-C V12-V13 V13A}} + I^{h}_{\text{RL terra-V13A}} \\
& \quad - I^{h}_{\text{PI-s V13A-V14A}} - I^{h}_{\text{PI-C V13-V14 V13A}} - I^{h}_{\text{PI-s V13A-V07A}} \\
& \quad - I^{h}_{\text{PI-C V13-V07 V13A}} + I^{h}_{\text{PI-s V10A-V13A}} - I^{h}_{\text{PI-C V10-V13 V13A}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V12-V13 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V12A-V13A}}$ |
| PI-C V12-V13 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V12-V13 V13A}}$ |
| RL terra-V13A | RL | 1.7199e-05 | $+I^{h}_{\text{RL terra-V13A}}$ |
| PI-serie V13-V14 | PI serie | 1.7437e-05 | $-I^{h}_{\text{PI-s V13A-V14A}}$ |
| PI-C V13-V14 (lado k) | PI shunt | 2.7083e-01 | $-I^{h}_{\text{PI-C V13-V14 V13A}}$ |
| PI-serie V13-V07 | PI serie | 4.3594e-05 | $-I^{h}_{\text{PI-s V13A-V07A}}$ |
| PI-C V13-V07 (lado k) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V13-V07 V13A}}$ |
| PI-serie V10-V13 | PI serie | 2.1797e-05 | $+I^{h}_{\text{PI-s V10A-V13A}}$ |
| PI-C V10-V13 (lado m) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V10-V13 V13A}}$ |

### Nó V13B

$$
\begin{aligned}
& 0.7585\,v_{\mathrm{V13B}} + 1.522\times 10^{-5}\,v_{\mathrm{V07A}} - 4.359\times 10^{-5}\,v_{\mathrm{V07B}} \\
& + 1.522\times 10^{-5}\,v_{\mathrm{V07C}} + 7.610\times 10^{-6}\,v_{\mathrm{V10A}} - 2.180\times 10^{-5}\,v_{\mathrm{V10B}} \\
& + 7.610\times 10^{-6}\,v_{\mathrm{V10C}} + 1.015\times 10^{-5}\,v_{\mathrm{V12A}} - 2.906\times 10^{-5}\,v_{\mathrm{V12B}} \\
& + 1.015\times 10^{-5}\,v_{\mathrm{V12C}} - 0.1517\,v_{\mathrm{V13A}} - 0.1517\,v_{\mathrm{V13C}} \\
& + 6.088\times 10^{-6}\,v_{\mathrm{V14A}} - 1.744\times 10^{-5}\,v_{\mathrm{V14B}} + 6.088\times 10^{-6}\,v_{\mathrm{V14C}} \\
& = I^{h}_{\text{PI-s V12B-V13B}} - I^{h}_{\text{PI-C V12-V13 V13B}} + I^{h}_{\text{RL terra-V13B}} \\
& \quad - I^{h}_{\text{PI-s V13B-V14B}} - I^{h}_{\text{PI-C V13-V14 V13B}} - I^{h}_{\text{PI-s V13B-V07B}} \\
& \quad - I^{h}_{\text{PI-C V13-V07 V13B}} + I^{h}_{\text{PI-s V10B-V13B}} - I^{h}_{\text{PI-C V10-V13 V13B}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V12-V13 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V12B-V13B}}$ |
| PI-C V12-V13 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V12-V13 V13B}}$ |
| RL terra-V13B | RL | 1.7199e-05 | $+I^{h}_{\text{RL terra-V13B}}$ |
| PI-serie V13-V14 | PI serie | 1.7437e-05 | $-I^{h}_{\text{PI-s V13B-V14B}}$ |
| PI-C V13-V14 (lado k) | PI shunt | 2.7083e-01 | $-I^{h}_{\text{PI-C V13-V14 V13B}}$ |
| PI-serie V13-V07 | PI serie | 4.3594e-05 | $-I^{h}_{\text{PI-s V13B-V07B}}$ |
| PI-C V13-V07 (lado k) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V13-V07 V13B}}$ |
| PI-serie V10-V13 | PI serie | 2.1797e-05 | $+I^{h}_{\text{PI-s V10B-V13B}}$ |
| PI-C V10-V13 (lado m) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V10-V13 V13B}}$ |

### Nó V13C

$$
\begin{aligned}
& 0.7585\,v_{\mathrm{V13C}} + 1.522\times 10^{-5}\,v_{\mathrm{V07A}} + 1.522\times 10^{-5}\,v_{\mathrm{V07B}} \\
& - 4.359\times 10^{-5}\,v_{\mathrm{V07C}} + 7.610\times 10^{-6}\,v_{\mathrm{V10A}} + 7.610\times 10^{-6}\,v_{\mathrm{V10B}} \\
& - 2.180\times 10^{-5}\,v_{\mathrm{V10C}} + 1.015\times 10^{-5}\,v_{\mathrm{V12A}} + 1.015\times 10^{-5}\,v_{\mathrm{V12B}} \\
& - 2.906\times 10^{-5}\,v_{\mathrm{V12C}} - 0.1517\,v_{\mathrm{V13A}} - 0.1517\,v_{\mathrm{V13B}} \\
& + 6.088\times 10^{-6}\,v_{\mathrm{V14A}} + 6.088\times 10^{-6}\,v_{\mathrm{V14B}} - 1.744\times 10^{-5}\,v_{\mathrm{V14C}} \\
& = I^{h}_{\text{PI-s V12C-V13C}} - I^{h}_{\text{PI-C V12-V13 V13C}} + I^{h}_{\text{RL terra-V13C}} \\
& \quad - I^{h}_{\text{PI-s V13C-V14C}} - I^{h}_{\text{PI-C V13-V14 V13C}} - I^{h}_{\text{PI-s V13C-V07C}} \\
& \quad - I^{h}_{\text{PI-C V13-V07 V13C}} + I^{h}_{\text{PI-s V10C-V13C}} - I^{h}_{\text{PI-C V10-V13 V13C}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V12-V13 | PI serie | 2.9062e-05 | $+I^{h}_{\text{PI-s V12C-V13C}}$ |
| PI-C V12-V13 (lado m) | PI shunt | 1.6250e-01 | $-I^{h}_{\text{PI-C V12-V13 V13C}}$ |
| RL terra-V13C | RL | 1.7199e-05 | $+I^{h}_{\text{RL terra-V13C}}$ |
| PI-serie V13-V14 | PI serie | 1.7437e-05 | $-I^{h}_{\text{PI-s V13C-V14C}}$ |
| PI-C V13-V14 (lado k) | PI shunt | 2.7083e-01 | $-I^{h}_{\text{PI-C V13-V14 V13C}}$ |
| PI-serie V13-V07 | PI serie | 4.3594e-05 | $-I^{h}_{\text{PI-s V13C-V07C}}$ |
| PI-C V13-V07 (lado k) | PI shunt | 1.0833e-01 | $-I^{h}_{\text{PI-C V13-V07 V13C}}$ |
| PI-serie V10-V13 | PI serie | 2.1797e-05 | $+I^{h}_{\text{PI-s V10C-V13C}}$ |
| PI-C V10-V13 (lado m) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V10-V13 V13C}}$ |

---

## Barra V14

**Forma matricial por blocos (fases A, B, C):**

$$
\begin{aligned}
& \underbrace{\begin{bmatrix}-6.529\times 10^{-4} & 6.529\times 10^{-4} & 0 \\ 0 & -6.529\times 10^{-4} & 6.529\times 10^{-4} \\ 6.529\times 10^{-4} & 0 & -6.529\times 10^{-4}\end{bmatrix}}_{\mathbf{G}_{V14,V04}}\,\begin{bmatrix}v_{\mathrm{V04A}} \\ v_{\mathrm{V04B}} \\ v_{\mathrm{V04C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-2.180\times 10^{-5} & 7.610\times 10^{-6} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & -2.180\times 10^{-5} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & 7.610\times 10^{-6} & -2.180\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V14,V09}}\,\begin{bmatrix}v_{\mathrm{V09A}} \\ v_{\mathrm{V09B}} \\ v_{\mathrm{V09C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}-1.744\times 10^{-5} & 6.088\times 10^{-6} & 6.088\times 10^{-6} \\ 6.088\times 10^{-6} & -1.744\times 10^{-5} & 6.088\times 10^{-6} \\ 6.088\times 10^{-6} & 6.088\times 10^{-6} & -1.744\times 10^{-5}\end{bmatrix}}_{\mathbf{G}_{V14,V13}}\,\begin{bmatrix}v_{\mathrm{V13A}} \\ v_{\mathrm{V13B}} \\ v_{\mathrm{V13C}}\end{bmatrix} \\
& + \underbrace{\begin{bmatrix}0.4876 & -0.09751 & -0.09751 \\ -0.09751 & 0.4876 & -0.09751 \\ -0.09751 & -0.09751 & 0.4876\end{bmatrix}}_{\mathbf{G}_{V14,V14}}\,\begin{bmatrix}v_{\mathrm{V14A}} \\ v_{\mathrm{V14B}} \\ v_{\mathrm{V14C}}\end{bmatrix} \\
& = \mathbf{I}_{V14}(t)
\end{aligned}
$$

onde $\mathbf{I}_{V14}(t)=-\sum_e \mathbf{A}_e\mathbf{I}^h_e(t-\Delta t)$ reúne os históricos dos elementos ligados à barra.

**Blocos [S]:**

- $\mathbf{G}_{V14,V04}$ = $\begin{bmatrix}-6.529\times 10^{-4} & 6.529\times 10^{-4} & 0 \\ 0 & -6.529\times 10^{-4} & 6.529\times 10^{-4} \\ 6.529\times 10^{-4} & 0 & -6.529\times 10^{-4}\end{bmatrix}$ S
- $\mathbf{G}_{V14,V09}$ = $\begin{bmatrix}-2.180\times 10^{-5} & 7.610\times 10^{-6} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & -2.180\times 10^{-5} & 7.610\times 10^{-6} \\ 7.610\times 10^{-6} & 7.610\times 10^{-6} & -2.180\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V14,V13}$ = $\begin{bmatrix}-1.744\times 10^{-5} & 6.088\times 10^{-6} & 6.088\times 10^{-6} \\ 6.088\times 10^{-6} & -1.744\times 10^{-5} & 6.088\times 10^{-6} \\ 6.088\times 10^{-6} & 6.088\times 10^{-6} & -1.744\times 10^{-5}\end{bmatrix}$ S
- $\mathbf{G}_{V14,V14}$ = $\begin{bmatrix}0.4876 & -0.09751 & -0.09751 \\ -0.09751 & 0.4876 & -0.09751 \\ -0.09751 & -0.09751 & 0.4876\end{bmatrix}$ S

**Equação por fase:**

### Nó V14A

$$
\begin{aligned}
& 0.4876\,v_{\mathrm{V14A}} - 6.529\times 10^{-4}\,v_{\mathrm{V04A}} + 6.529\times 10^{-4}\,v_{\mathrm{V04B}} \\
& - 2.180\times 10^{-5}\,v_{\mathrm{V09A}} + 7.610\times 10^{-6}\,v_{\mathrm{V09B}} + 7.610\times 10^{-6}\,v_{\mathrm{V09C}} \\
& - 1.744\times 10^{-5}\,v_{\mathrm{V13A}} + 6.088\times 10^{-6}\,v_{\mathrm{V13B}} + 6.088\times 10^{-6}\,v_{\mathrm{V13C}} \\
& - 0.09751\,v_{\mathrm{V14B}} - 0.09751\,v_{\mathrm{V14C}} \\
& = I^{h}_{\text{PI-s V13A-V14A}} - I^{h}_{\text{PI-C V13-V14 V14A}} - I^{h}_{\text{PI-s V14A-V09A}} \\
& \quad - I^{h}_{\text{PI-C V14-V09 V14A}} + I^{h}_{\text{Trafo X0007B w2}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V13-V14 | PI serie | 1.7437e-05 | $+I^{h}_{\text{PI-s V13A-V14A}}$ |
| PI-C V13-V14 (lado m) | PI shunt | 2.7083e-01 | $-I^{h}_{\text{PI-C V13-V14 V14A}}$ |
| PI-serie V14-V09 | PI serie | 2.1797e-05 | $-I^{h}_{\text{PI-s V14A-V09A}}$ |
| PI-C V14-V09 (lado k) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V14-V09 V14A}}$ |
| Trafo X0007B | Trafo | 4.5236e-05 | $+I^{h}_{\text{Trafo X0007B w2}}$ |

### Nó V14B

$$
\begin{aligned}
& 0.4876\,v_{\mathrm{V14B}} - 6.529\times 10^{-4}\,v_{\mathrm{V04B}} + 6.529\times 10^{-4}\,v_{\mathrm{V04C}} \\
& + 7.610\times 10^{-6}\,v_{\mathrm{V09A}} - 2.180\times 10^{-5}\,v_{\mathrm{V09B}} + 7.610\times 10^{-6}\,v_{\mathrm{V09C}} \\
& + 6.088\times 10^{-6}\,v_{\mathrm{V13A}} - 1.744\times 10^{-5}\,v_{\mathrm{V13B}} + 6.088\times 10^{-6}\,v_{\mathrm{V13C}} \\
& - 0.09751\,v_{\mathrm{V14A}} - 0.09751\,v_{\mathrm{V14C}} \\
& = I^{h}_{\text{PI-s V13B-V14B}} - I^{h}_{\text{PI-C V13-V14 V14B}} - I^{h}_{\text{PI-s V14B-V09B}} \\
& \quad - I^{h}_{\text{PI-C V14-V09 V14B}} + I^{h}_{\text{Trafo X0007C w2}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V13-V14 | PI serie | 1.7437e-05 | $+I^{h}_{\text{PI-s V13B-V14B}}$ |
| PI-C V13-V14 (lado m) | PI shunt | 2.7083e-01 | $-I^{h}_{\text{PI-C V13-V14 V14B}}$ |
| PI-serie V14-V09 | PI serie | 2.1797e-05 | $-I^{h}_{\text{PI-s V14B-V09B}}$ |
| PI-C V14-V09 (lado k) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V14-V09 V14B}}$ |
| Trafo X0007C | Trafo | 4.5236e-05 | $+I^{h}_{\text{Trafo X0007C w2}}$ |

### Nó V14C

$$
\begin{aligned}
& 0.4876\,v_{\mathrm{V14C}} + 6.529\times 10^{-4}\,v_{\mathrm{V04A}} - 6.529\times 10^{-4}\,v_{\mathrm{V04C}} \\
& + 7.610\times 10^{-6}\,v_{\mathrm{V09A}} + 7.610\times 10^{-6}\,v_{\mathrm{V09B}} - 2.180\times 10^{-5}\,v_{\mathrm{V09C}} \\
& + 6.088\times 10^{-6}\,v_{\mathrm{V13A}} + 6.088\times 10^{-6}\,v_{\mathrm{V13B}} - 1.744\times 10^{-5}\,v_{\mathrm{V13C}} \\
& - 0.09751\,v_{\mathrm{V14A}} - 0.09751\,v_{\mathrm{V14B}} \\
& = I^{h}_{\text{PI-s V13C-V14C}} - I^{h}_{\text{PI-C V13-V14 V14C}} - I^{h}_{\text{PI-s V14C-V09C}} \\
& \quad - I^{h}_{\text{PI-C V14-V09 V14C}} + I^{h}_{\text{Trafo X0007A w2}}
\end{aligned}
$$

| Elemento | Tipo | contribuição a G_kk [S] | termo em I_k |
|---|---|---|---|
| PI-serie V13-V14 | PI serie | 1.7437e-05 | $+I^{h}_{\text{PI-s V13C-V14C}}$ |
| PI-C V13-V14 (lado m) | PI shunt | 2.7083e-01 | $-I^{h}_{\text{PI-C V13-V14 V14C}}$ |
| PI-serie V14-V09 | PI serie | 2.1797e-05 | $-I^{h}_{\text{PI-s V14C-V09C}}$ |
| PI-C V14-V09 (lado k) | PI shunt | 2.1667e-01 | $-I^{h}_{\text{PI-C V14-V09 V14C}}$ |
| Trafo X0007A | Trafo | 4.5236e-05 | $+I^{h}_{\text{Trafo X0007A w2}}$ |