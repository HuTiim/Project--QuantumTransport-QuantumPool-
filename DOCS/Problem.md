# Problem

## 1. Enunciado

Investigar o caos clássico e quântico em uma cavidade bidimensional derivada de `figures/inomeado.svg`. A região branca interna ao contorno preto constitui o sistema bilhar. Dois retângulos azuis são convertidos em leads Kwant horizontais semi-infinitos acoplados às laterais esquerda e direita.

O sistema é modelado por uma lattice tight-binding quadrada com hopping unitário entre primeiros vizinhos. A cavidade fechada utiliza Hamiltoniano hermitiano com $\epsilon_i=0$; o sistema aberto acrescenta os dois leads externos.

A temperatura é zero e não há campo magnético externo.

A pergunta central é:

> Como a geometria lateralmente aberta modifica o transporte, a dinâmica clássica, o espectro fechado e a distribuição espacial dos estados quânticos do bilhar?

## 2. Modelo físico

$$
H=\sum_i \epsilon_i c_i^\dagger c_i - t \sum_{\langle i,j \rangle} (c_i^\dagger c_j + c_j^\dagger c_i).
$$.

Adota-se $a=1$, $t=1$ e $\epsilon_i=0$ dentro da cavidade.

## 3. Geometria atual

- Arquivo de entrada: `figures/inomeado.svg`.
- Interior branco: região permitida da cavidade.
- Contorno preto: fronteira rígida da cavidade.
- Retângulo azul esquerdo: lead externo esquerdo.
- Retângulo azul direito: lead externo direito.
- Grade numérica atual: $100	imes100$.
- Cálculo: `scripts/build_svg_geometries.py`.
- Dados: `data/svg_geometries.npz`.
- Notebook de visualização: `notebooks/plot_svg_geometry.ipynb`.

Os leads são horizontais e semi-infinitos. Suas interfaces estão nas laterais da máscara, com propagação de fora para dentro da cavidade.

## 4. Observáveis do estudo

1. Seção de Poincaré clássica $(s,p)$.
2. Expoente de Lyapunov aproximado por renormalização.
3. Autovalores da cavidade fechada.
4. Razões de separações consecutivas após desenrolamento.
5. Densidade espacial dos estados candidatos a cicatrizes.
6. Índice $I_n$ de concentração espacial pelo indicador R37.
7. Transmissão, densidade e corrente do sistema aberto quando implementadas.

## 5. Metodologia atual

1. Gerar a máscara em `scripts/build_svg_geometries.py`.
2. Identificar os contatos laterais azuis e anexar leads horizontais externos no notebook Kwant.
3. Propagar trajetórias clássicas com reflexão especular em `scripts/calculate_classical_chaos.py`.
4. Construir o espectro fechado e candidatos a cicatrizes em `scripts/calculate_quantum_scar_spectrum.py`.
5. Ler os arquivos `.npz` apenas em notebooks de plotagem.
6. Comparar Poincaré, estatística espectral e densidades sem confundir indicadores isolados com prova de caos.

## 6. Critérios de sucesso

- A cavidade contém somente sítios dentro da máscara branca.
- Existem exatamente dois leads independentes e semi-infinitos.
- Os leads são horizontais e acoplados às laterais esquerda e direita.
- Poincaré usa impactos reais na fronteira.
- O espectro fechado é desenrolado antes das estatísticas.
- Candidatos a cicatrizes são apenas interpretados cautelosamente.
- Resultados são rastreáveis a scripts, equações, notebooks e arquivos NPZ.
