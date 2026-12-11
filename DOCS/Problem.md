# Problem

## 1. Objetivo

Investigar o transporte quântico em uma cavidade bidimensional aberta derivada de `figures/inomeado.svg`. A região branca limitada pelo contorno preto constitui a cavidade; dois retângulos azuis definem os contatos laterais esquerdo e direito.

## 2. Modelo

O sistema é representado por uma lattice tight-binding quadrada:

$$
H=\sum_i \epsilon_i c_i^\dagger c_i-t\sum_{\langle i,j\rangle}(c_i^\dagger c_j+c_j^\dagger c_i).
$$

Adota-se $a=1$, $t=1$ e $\epsilon_i=0$ nos sítios internos da cavidade.

## 3. Geometria implementada

- arquivo de entrada: `figures/inomeado.svg`;
- lattice: $100\times100$;
- sítios internos: 2344;
- lead esquerdo: acoplado à lateral esquerda;
- lead direito: acoplado à lateral direita;
- ambos os leads são horizontais e semi-infinitos;
- sem campo magnético;
- temperatura zero;
- faixa estudada: $E/t\in[-1.8,1.8]$.

A grade e os contatos são construídos por `scripts/build_svg_geometries.py` e registrados em `data/svg_geometries.npz`.

## 4. Observáveis calculados

1. matriz de espalhamento $S(E)$;
2. transmissão esquerda→direita e direita→esquerda;
3. número de modos propagantes por terminal;
4. fator de Fano bidirecional;
5. densidade local $|\psi(E)|^2$ para cada sentido de entrada;
6. corrente local nos enlaces da lattice;
7. erro de unitividade de $S(E)$.

## 5. Metodologia efetivamente implementada

1. rasterizar o interior da cavidade;
2. construir os sítios e hoppings em Kwant;
3. anexar os dois leads horizontais;
4. calcular $S(E)$ em 401 energias;
5. extrair transmissores e modos propagantes;
6. calcular o Fano pelas submatrizes de transmissão;
7. calcular funções de onda e densidades locais;
8. calcular a corrente nos links usando `kwant.operator.Current`;
9. salvar os dados em arquivos `.npz`;
10. visualizar os resultados no notebook `plot_fano.ipynb`.

## 6. Critérios de validação

- a matriz $S$ deve satisfazer $SS^\dagger\approx I$;
- os dois sentidos devem ser consistentes por recíproca numérica;
- o número de canais deve ser calculado por `smatrix.num_propagating`;
- o Fano deve obedecer à definição por $Q=t^\dagger t$;
- densidades e correntes devem referir-se ao terminal injetor explícito;
- os mapas devem ser mascarados para a região interna da cavidade.

## 7. Conclusão da entrega

A transmissão média LR/RL foi $2.263742$, com 3–6 modos propagantes por terminal. O Fano simétrico médio foi $0.262013$, próximo de $0.25$. O erro máximo de unitividade foi $1.535\times10^{-12}$.

A proximidade com $0.25$ é uma evidência auxiliar. O Fano isolado não constitui demonstração definitiva de caos quântico.
