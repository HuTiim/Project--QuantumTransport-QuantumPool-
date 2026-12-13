# Report: transporte quântico em bilhares abertos

## 1. Objetivo e escopo

Este relatório registra o formalismo utilizado para estudar uma cavidade bidimensional aberta derivada de `figures/inomeado.svg`. O sistema é descrito por uma lattice tight-binding quadrada acoplada a dois leads horizontais semi-infinitos: esquerdo e direito.

O documento cobre apenas os conceitos e equações efetivamente usados nos scripts e notebooks:

- construção da geometria da cavidade e dos contatos;
- Hamiltoniano de lattice e bandas dos leads;
- matriz de espalhamento, transmissão e modos propagantes;
- fator de Fano bidirecional;
- densidade local e corrente nos enlaces;
- validação da unitaridade da matriz $S$.

Não são tratados neste projeto espectro fechado, mapas clássicos de Poincaré, expoentes de Lyapunov, atraso de Smith, cicatrizes ou suscetibilidade geométrica.

## 2. Geometria da cavidade

A região branca limitada pelo contorno preto do SVG constitui a cavidade. Os dois retângulos azuis definem a largura e a posição das interfaces laterais. Cada região é rasterizada em uma grade fixa de $100\times100$ sítios.

### Equação R7 — Região da cavidade

Um sítio da lattice pertence à cavidade se estiver no interior da região delimitada pelo contorno preto:

$$
(i,j)\in\Omega\quad\Longleftrightarrow\quad(i,j)\text{ está no interior da região branca},
\tag{R7}
$$

onde $i,j\in\{0,\ldots,99\}$ são linha e coluna da grade. Na implementação atual, $\Omega$ contém 2344 sítios. A máscara e as coordenadas são armazenadas em `data/svg_geometries.npz`.

### Equação R9 — Contatos laterais

Os contatos são obtidos pela projeção dos retângulos azuis nas bordas ocupadas da máscara:

$$
C_L=\{(i,j_L)\in\Omega:j_L=\min j\ \text{na linha }i\},
\qquad
C_R=\{(i,j_R)\in\Omega:j_R=\max j\ \text{na linha }i\},
\tag{R9}
$$

onde $C_L$ e $C_R$ contêm os sítios de acoplamento aos leads esquerdo e direito, respectivamente. O projeto usa seis sítios em cada lado.

## 3. Modelo tight-binding

### Equação R1 — Hamiltoniano

O sistema é representado pela lattice quadrada com um orbital por sítio:

$$
H=\sum_i\epsilon_i c_i^\dagger c_i
-t\sum_{\langle i,j\rangle}
\left(c_i^\dagger c_j+c_j^\dagger c_i\right).
\tag{R1}
$$

Na implementação,

$$
a=1,\qquad t=1,\qquad \epsilon_i=0,
$$

para todos os sítios internos da cavidade.

Na forma matricial usada pelo cálculo,

$$
[H]_{ij}=\begin{cases}
\epsilon_i,&i=j,\\
-t,&i\text{ e }j\text{ são primeiros vizinhos},\\
0,&\text{nos demais pares}.
\end{cases}
\tag{R2}
$$

## 4. Leads e modos propagantes

Cada terminal é um lead quadrado semi-infinito horizontal. O lead esquerdo possui simetria translacional na direção negativa de $x$, enquanto o lead direito possui simetria na direção positiva.

### Equação R10 — Banda de um lead quadrado

Para um lead infinito com hopping $-t$ e energia local nula,

$$
E(k_x,k_y)=\epsilon_L-2t\cos(k_xa)-2t\cos(k_ya).
\tag{R10}
$$

Com $\epsilon_L=0$, $a=1$ e $t=1$, a banda estende-se aproximadamente de $-4$ a $4$. A varredura efetiva é

$$
\frac{E}{t}\in[-1.8,1.8],
$$

com 401 energias igualmente espaçadas.

Em cada energia, Kwant determina o número de canais abertos por `smatrix.num_propagating`. Na execução atual, o lead esquerdo e o lead direito possuem entre 3 e 6 modos propagantes.

## 5. Espalhamento quântico

### Equação R12 — Função de Green de retardo

A resposta da cavidade aberta é calculada por Kwant a partir da matriz de Green de retardo:

$$
G^r(E)=\left[E-H_c-\sum_m\Sigma_m^r(E)+i0^+\right]^{-1},
\tag{R12}
$$

onde $H_c$ é o Hamiltoniano da cavidade e $\Sigma_m^r(E)$ é a autocarreira retardo do terminal $m$.

### Equação R13 — Matriz de espalhamento

Para os terminais $m,n\in\{1,2\}$, a matriz de espalhamento é

$$
S(E)=\begin{bmatrix}S_{11}&S_{12}\\S_{21}&S_{22}\end{bmatrix},
\qquad
S^\dagger S\approx I.
\tag{R13}
$$

Para um estado incidente no canal $\alpha$ do terminal $n$, o elemento $S_{m\beta,n\alpha}$ representa a amplitude do canal emergente $\beta$ no terminal $m$.

### Equação R14 — Transmissão

A transmissão do terminal $n$ para o terminal $m$ é

$$
T_{mn}(E)=\sum_{\alpha\in n}\sum_{\beta\in m}
\left|S_{m\beta,n\alpha}(E)\right|^2,
\qquad m\neq n.
\tag{R14}
$$

O projeto calcula $T_{LR}=T_{12}$ e $T_{RL}=T_{21}$.

### Equação R15 — Condutância adimensional

Na temperatura zero, a condutância por spin é

$$
G_{mn}(E)=G_0T_{mn}(E),
\qquad G_0=\frac{2e^2}{h}.
\tag{R15}
$$

Como o modelo não inclui degenerescência de spin explicitamente, os gráficos apresentam $T(E)$ e a etiqueta equivalente $G/G_0$, ambas adimensionais.

## 6. Ruído de transmissão e fator de Fano

Para uma direção de transmissão, seja

$$
Q=t^\dagger t,
$$

onde $t$ é a submatriz que representa a transmissão entre os dois leads. Os autovalores $q_k$ de $Q$ pertencem ao intervalo $[0,1]$.

### Equação R15a — Transmissão, ruído e Fano

$$
T=\operatorname{Tr}Q,
\qquad
P=\operatorname{Tr}\left[Q(I-Q)\right],
\qquad
F=\frac{P}{T},
\qquad T>0.
\tag{R15a}
$$

A quantidade $P$ representa o ruído de partição dos canais transmitidos, e $F$ é o fator de Fano da direção considerada.

### Equação R15b — Fano bidirecional

Os fatores LR e RL são definidos separadamente:

$$
F_{LR}=\frac{P_{LR}}{T_{LR}},
\qquad
F_{RL}=\frac{P_{RL}}{T_{RL}},
$$

e o indicador simétrico usado nas figuras é

$$
F_{\rm sym}(E)=\frac{F_{LR}(E)+F_{RL}(E)}{2}.
\tag{R15b}
$$

### Equação R39 — Média energética do Fano simétrico

Para a janela discreta $\mathcal E$ com 401 pontos,

$$
\langle F\rangle
=
\frac{1}{|\mathcal E|}
\sum_{E_k\in\mathcal E}F_{\rm sym}(E_k).
\tag{R39}
$$

Na execução atual, $\langle F\rangle=0.262013$. Este valor descreve a média da faixa calculada e não constitui, isoladamente, uma demonstração de caos quântico.

## 7. Densidade local

Para o estado dispersivo $\psi(E)$ incidente por um terminal específico, a densidade local na rede é

$$
\rho_i(E)=\left|\psi_i(E)\right|^2.
\tag{R16}
$$

A função de onda é somada sobre todos os canais propagantes de entrada disponíveis no lead indicado. Os mapas LR e RL referem-se explicitamente aos sentidos de entrada e não são intercambiáveis.

Os mapas são mascarados pela região $\Omega$ antes da visualização. Eles representam probabilidade relativa e não podem ser interpretados como estados próprios da cavidade fechada.

## 8. Corrente nos enlaces

### Equação R20 — Corrente local em um enlace

Para um enlace entre os sítios $i$ e $j$ com amplitude de hopping $t_{ij}$,

$$
J_{ij}(E)
=
\frac{2}{\hbar}
\operatorname{Im}\left[
\psi_i^*(E)t_{ij}\psi_j(E)
\right].
\tag{R20}
$$

Na lattice quadrada usada neste projeto, $t_{ij}=-1$ nos enlaces reais. Kwant calcula as correntes por `kwant.operator.Current`; o notebook agrega os valores nas células espaciais e representa o fluxo por setas normalizadas.

Os mapas LR e RL são associados às funções de onda incidentes pela esquerda e pela direita, respectivamente.

## 9. Validação numérica

### Equação R23 — Unitatividade da matriz $S$

A conservação de probabilidade exige

$$
SS^\dagger-I\approx0.
\tag{R23}
$$

A implementação mede

$$
\varepsilon_S(E)
=
\max_{mn}
\left|\left[SS^\dagger-I\right]_{mn}\right|.
\tag{R24}
$$

Na execução atual, o erro máximo é $1.535\times10^{-12}$, compatível com conservação numérica da probabilidade.

Também é calculada a recíproca numérica:

$$
|T_{LR}-T_{RL}|\approx0,
$$

com diferença máxima igual a $3.303\times10^{-12}$.

## 10. Metodologia implementada

O fluxo reproduzível é dividido em três etapas numéricas e uma etapa de plotagem:

1. `scripts/build_svg_geometries.py` lê o SVG, rasteriza $\Omega$, determina $C_L$ e $C_R$, e salva `data/svg_geometries.npz`.
2. `scripts/calculate_quantum_transport.py` constrói o sistema tight-binding, calcula $S(E)$, transmissões, canais, densidades e correntes, e salva `data/quantum_transport.npz`.
3. `scripts/calculate_fano.py` recalcula os blocos de transmissão LR/RL e salva `data/fano_transport.npz`.
4. `notebooks/plot_svg_geometry.ipynb` e `notebooks/plot_fano.ipynb` lêem os arquivos `.npz` e produzem as figuras, sem realizar o cálculo científico principal.

## 11. Premissas e limitações

- $a=t=1$; todas as energias são medidas em unidades adimensionais $E/t$.
- Não há campo magnético externo.
- Os sítios internos possuem potencial nulo.
- Os leads são horizontais, semi-infinitos e acoplados às laterais da cavidade.
- A temperatura é zero.
- A lattice quadrada representa aproximadamente a geometria contínua do SVG.
- Oscilações da transmissão ou da densidade não são prova de caos por si só.
- A média do Fano próxima de $0.25$ é uma evidência auxiliar compatível com uma referência simples, não uma classificação conclusiva.
- Os mapas locais dependem do terminal incidente e da seleção de canais propagantes.
