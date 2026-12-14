# Results

## 1. Como ler este documento

Este arquivo organiza os resultados obtidos pelo projeto. Cada seção apresenta:

1. o que foi calculado;
2. como o cálculo foi realizado;
3. quais dados foram produzidos;
4. o significado físico do resultado;
5. o limite da interpretação.

As equações citadas estão definidas em `DOCS/Report.md`. Os cálculos são realizados pelos scripts Python e os gráficos são produzidos pelos notebooks Jupyter a partir dos arquivos `.npz`.

## 2. Configuração geral do estudo

A cavidade foi construída em uma lattice tight-binding quadrada de $100\times100$ sítios. Foram usados:

- 2344 sítios internos;
- seis sítios de contato em cada terminal;
- um lead horizontal à esquerda;
- um lead horizontal à direita;
- hopping $t=-1$;
- potencial interno nulo;
- energia adimensional $E/t\in[-1.8,1.8]$;
- 401 pontos de energia;
- nove energias representativas para os mapas locais.

A grade não representa uma geometria contínua exata, mas uma aproximação discreta da cavidade obtida a partir do SVG.

## Resultado G1 — Geometria lateral

### O que foi calculado

A região branca do arquivo `figures/inomeado.svg` foi convertida em uma máscara binária. Em seguida, os dois retângulos azuis foram projetados nas bordas esquerda e direita da cavidade para definir os contatos.

- Equações: R7 e R9;
- Cálculo: `scripts/build_svg_geometries.py`;
- Dados: `data/svg_geometries.npz`;
- Plotagem: `notebooks/plot_svg_geometry.ipynb`;
- Grade: $100\times100$;
- Sítios internos: 2344;
- Contatos laterais: 6 sítios em cada lado.

### Interpretação

A máscara identifica quais sítios pertencem à cavidade e quais sítios podem ser acoplados aos leads. Essa etapa determina a geometria efetivamente usada nas contas seguintes.

## Resultado T1 — Transporte lateral completo

### O que foi calculado

O sistema aberto foi construído em Kwant com dois leads horizontais semi-infinitos. A cada energia, o código calculou:

- a matriz de espalhamento $S(E)$;
- a transmissão esquerda→direita $T_{LR}(E)$;
- a transmissão direita→esquerda $T_{RL}(E)$;
- o número de canais propagantes em cada lead;
- a densidade local para as duas direções de entrada;
- a corrente nos enlaces da lattice;
- o erro de unitividade da matriz $S(E)$.

- Equações: R12–R16 e R20–R24;
- Cálculo: `scripts/calculate_quantum_transport.py`;
- Dados: `data/quantum_transport.npz`;
- Plotagem: `notebooks/plot_fano.ipynb`.

### Transmissão e canais

Os valores obtidos foram:

- transmissão média LR: $2.263742$;
- transmissão média RL: $2.263742$;
- diferença máxima LR–RL: $3.303\times10^{-12}$;
- canais propagantes: de 3 a 6 por terminal;
- erro máximo de unitividade: $1.535\times10^{-12}$.

### Como interpretar a transmissão

A transmissão representa quantos modos efetivamente atravessam a cavidade em uma dada energia. Ela é definida a partir dos elementos da matriz de espalhamento pela Eq. R14.

Na faixa estudada, existem entre 3 e 6 modos propagantes em cada lead. O número de canais não precisa coincidir com a transmissão: canais parcialmente refletidos ou parcialmente transmitidos contribuem com valores entre 0 e 1.

As transmissões LR e RL são praticamente iguais em toda a faixa. Essa reciprocidade é compatível com o caráter linear e sem campo magnético do sistema.

### Como interpretar os canais

A quantidade $N_{\mathrm{ch}}(E)$ indica quantos estados podem se propagar no lead naquela energia. Ela não representa diretamente a transmissão total, pois um canal pode estar aberto e ainda assim transmitir pouco para o terminal oposto.

### Como interpretar a unitatividade

Para um sistema aberto sem perdas internas, a matriz de espalhamento deve satisfazer

$$
SS^\dagger\approx I.
$$

A diferença máxima obtida foi $1.535\times10^{-12}$. Esse valor é muito próximo da precisão numérica, indicando que o fluxo incidente é bem conservado no conjunto dos dois leads.

## Resultado F1 — Fator de Fano bidirecional

### O que foi calculado

O fator de Fano mede quanto da transmissão total é afetada pelo ruído de partição entre os canais. Para cada sentido, a submatriz de transmissão $t$ foi usada para construir

$$
Q=t^\dagger t.
$$

Em seguida, foram calculados:

$$
T=\operatorname{Tr}Q,
\qquad
P=\operatorname{Tr}[Q(I-Q)],
\qquad
F=\frac{P}{T}.
$$

- Equações: R15a e R15b;
- Cálculo: `scripts/calculate_fano.py`;
- Dados: `data/fano_transport.npz`;
- Plotagem: `notebooks/plot_fano.ipynb`.

### Resultados

Na faixa de 401 energias:

- Fano LR médio: $0.262013$;
- Fano RL médio: $0.262013$;
- Fano simétrico médio: $0.262013$;
- intervalo do Fano simétrico: $0.044576$–$0.704287$;
- erro máximo de unitividade: $1.535\times10^{-12}$.

### Como interpretar o Fano

Os autovalores de $Q$ representam a transmissão de cada canal próprio:

- um autovalor próximo de 1 corresponde a transmissão quase completa;
- um autovalor próximo de 0 corresponde a reflexão quase completa;
- um autovalor entre 0 e 1 representa transmissão parcial e contribui para o ruído.

O Fano é pequeno quando poucos canais são parcialmente transmitidos e maior quando a transmissão se distribui de forma mais incerta entre os canais.

O Fano médio ficou próximo de $0.25$, mas seu valor varia bastante com a energia. Portanto, a média mostra apenas uma tendência da faixa calculada. Ela não deve ser usada isoladamente para afirmar caos quântico.

## Resultado D1 — Densidade local

### O que foi calculado

Para cada entrada representativa, Kwant forneceu uma função de onda espalhada $\psi(E)$. A densidade local foi calculada pela Eq. R16:

$$
\rho_i(E)=|\psi_i(E)|^2.
$$

Os mapas foram mascarados pela região interna da cavidade. Foram gerados nove mapas para entrada pela esquerda e nove mapas para entrada pela direita.

- Equação: R16;
- Dados: `data/quantum_transport.npz`;
- Plotagem: `notebooks/plot_fano.ipynb`;

![Densidades locais do transporte](../figures/quantum_transport_density_maps.png)

### Como interpretar

A densidade local representa a probabilidade relativa de encontrar o estado espalhado em cada região da lattice. Regiões com valores altos são regiões atravessadas ou ocupadas pela onda incidente.

Os mapas não representam estados próprios da cavidade fechada. Como são obtidos de uma solução de espalhamento, eles dependem do terminal de entrada e da energia considerada.

Comparar os mapas LR e RL permite observar como a direção da entrada altera a distribuição espacial da função de onda. Uma concentração em uma região não prova a existência de uma órbita periódica ou cicatriz clássica.

## Resultado C1 — Corrente nos enlaces

### O que foi calculado

A corrente quântica foi calculada em cada enlace da lattice com `kwant.operator.Current`, conforme o conceito associado à Eq. R20:

$$
J_{ij}
=
\frac{2}{\hbar}
\operatorname{Im}\left(\psi_i^*t_{ij}\psi_j\right).
$$

Os valores foram agregados em uma grade espacial e representados por setas normalizadas.

- Equação: R20;
- Dados: `data/quantum_transport.npz`;
- Plotagem: `notebooks/plot_fano.ipynb`.

![Mapa de fluxo da corrente quântica](../figures/quantum_transport_current_flow.png)

### Como interpretar

O mapa indica a direção e a intensidade relativa do fluxo entre regiões da cavidade. Setas maiores representam enlaces de maior corrente dentro da normalização adotada.

Diferentemente da densidade, que mostra onde a probabilidade está distribuída, a corrente mostra como essa probabilidade se move pelos enlaces da lattice.

Os resultados LR e RL devem ser interpretados como fluxos associados a entradas diferentes. Caminhos dominantes podem aparecer em diferentes regiões quando o terminal incidente é trocado.

## Figuras do transporte

![Espectro de transmissão, canais, Fano e unitividade](../figures/quantum_transport_spectrum.png)

![Fator de Fano bidirecional](../figures/fano_transport.png)

## Conclusão física

A cavidade aberta realiza transporte coerente por um conjunto finito de canais laterais. A unitatividade da matriz $S$ mostra que o fluxo incidente é conservado. A reciprocidade $T_{LR}\approx T_{RL}$ indica que os sentidos esquerdo→direita e direita→esquerdo apresentam, numericamente, a mesma transmissão global.

A transmissão média $T\approx2.264$ mostra que, em média, mais de dois canais efetivos participam do transporte ao longo da faixa estudada. Esse valor não corresponde a um número inteiro de canais porque os canais podem ter transmissão parcial.

O Fano médio $0.262013$ é próximo da referência $0.25$, mas varia de $0.044576$ a $0.704287$. Esse intervalo demonstra que o ruído de transmissão depende fortemente da energia. A média ajuda a resumir a faixa, mas não contém toda a informação do espectro.

Os mapas de densidade mostram a distribuição espacial da onda espalhada. Os mapas de corrente mostram os caminhos usados pelo fluxo quântico. Juntos, esses resultados permitem verificar onde a probabilidade se concentra e como ela atravessa a cavidade.

Fisicamente, a entrega demonstra:

1. conservação da probabilidade pela unitatividade numérica;
2. reciprocidade das transmissões LR e RL;
3. variação de 3 a 6 canais propagantes;
4. transmissão parcial dependente da energia;
5. ruído de partição caracterizado pelo Fano;
6. distribuição espacial de densidade e corrente para duas entradas.

Os resultados não demonstram caos quântico isoladamente. Não foram calculados neste projeto mapas clássicos de Poincaré, expoentes de Lyapunov, espectros fechados, estatísticas espectrais, atrasos de Smith, ensemble RMT ou cicatrizes. Em particular, o valor médio do Fano próximo de $0.25$ é uma evidência auxiliar, não uma prova definitiva de dinâmica caótica.
