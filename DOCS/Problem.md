# Problem

## 1. Enunciado

Investigar o transporte quântico em uma cavidade bidimensional deformada acoplada a dois terminais elétricos semi-infinitos, posicionados à esquerda e à direita conforme `figures/geometry_comparison.svg`.

O sistema é modelado em uma lattice tight-binding quadrada com Kwant. O terminal esquerdo é fonte e o terminal direito é aterramento no estudo bidirecional.

A temperatura é zero e não há campo magnético externo.

A pergunta central é:

> Como a geometria deformada modifica o transporte quântico, a distribuição espacial das ondas, o espectro fechado e os observáveis característicos de um bilhar quântico aberto com dois terminais?

## 2. Modelo físico

$$
H=\sum_i\epsilon_i c_i^\dagger c_i-t\sum_{\langle i,j\rangle}(c_i^\dagger c_j+c_j^\dagger c_i).
$$

Adota-se $a=1$, $t=1$, $
\epsilon_i=0$ e hopping unitário entre primeiros vizinhos.

## 3. Geometria

A cavidade é representada por uma máscara de lattice $120\times120$ derivada da geometria visual em `geometry_comparison.svg`. Dois terminais azuis são acoplados à fronteira: um à esquerda e um à direita.

## 4. Observáveis

1. Transmissão $T_{mn}(E)$ e condutância $G_{mn}(E)$.
2. Densidade local $\rho_i(E)=|\psi_i(E)|^2$.
3. Corrente nos links da lattice.
4. Autovalores da cavidade fechada.
5. Separações de níveis e razões consecutivas.
6. Fator de Fano bidirecional a partir de $t^\dagger t$.
7. Ergódicidade espacial da densidade.

## 5. Metodologia

1. Construir a máscara em `scripts/build_geometries.py`.
2. Projetar dois terminais sobre a fronteira.
3. Calcular transporte em `scripts/calculate_transport.py`.
4. Calcular densidade e corrente em `scripts/calculate_local.py`.
5. Calcular espectro em `scripts/calculate_spectrum.py`.
6. Validar unitividade em `scripts/validate_convergence.py`.
7. Calcular indicadores consolidados em `scripts/calculate_quantum_chaos.py`.
8. Usar notebooks somente para leitura dos NPZ e plotagem.

## 6. Critérios de sucesso

- Existem exatamente dois terminais independentes e semi-infinitos.
- Todas as matrizes têm dimensão $2\times2$ no modelo bidirecional.
- A matriz S é unitária dentro da precisão numérica disponível.
- Densidade, corrente e transmissão usam os mesmos parâmetros físicos.
- Resultados e figuras são rastreáveis aos dados NPZ e às equações de `DOCS/Report.md`.
