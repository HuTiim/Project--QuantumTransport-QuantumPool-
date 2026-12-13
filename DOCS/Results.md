# Results

## Resultado G1 — Geometria lateral

- Equações: R6–R7.
- Cálculo: `scripts/build_svg_geometries.py`.
- Dados: `data/svg_geometries.npz`.
- Plotagem: `notebooks/plot_svg_geometry.ipynb`.
- Grade: $100\times100$.
- Sítios internos: 2344.
- Contatos laterais: 6 sítios em cada lado.

A região branca é convertida em cavidade e os retângulos azuis são associados às interfaces laterais esquerda e direita.

## Resultado F1 — Fator de Fano bidirecional

- Equações: R15a–R15b.
- Cálculo: `scripts/calculate_fano.py`.
- Dados: `data/fano_transport.npz`.
- Plotagem: `notebooks/plot_fano.ipynb`.
- Energia: $E/t\in[-1.8,1.8]$, com 401 pontos.

Os resultados de 401 energias são:

- Fano LR médio: $0.262013$;
- Fano RL médio: $0.262013$;
- Fano simétrico médio: $0.262013$;
- intervalo do Fano simétrico: $0.044576$–$0.704287$;
- erro máximo de unitividade: $1.535\times10^{-12}$.

A média aproxima-se da referência simétrica $F=0.25$, mas não constitui prova isolada de caos quântico.

## Resultado T1 — Transporte lateral completo

- Equações: R13–R22.
- Cálculo: `scripts/calculate_quantum_transport.py`.
- Dados: `data/quantum_transport.npz`.
- Plotagem: `notebooks/plot_fano.ipynb`.
- Grade: $100\times100$, 2344 sítios internos.
- Energia: $E/t\in[-1.8,1.8]$, com 401 pontos.
- Mapas locais: nove energias representativas em cada direção de entrada.

### Transmissão e modos

- transmissão média LR: $2.263742$;
- transmissão média RL: $2.263742$;
- diferença máxima LR-RL: $3.303\times10^{-12}$;
- canais propagantes: de 3 a 6 por terminal;
- erro máximo de unitividade: $1.535\times10^{-12}$.

### Densidade local

As funções de onda espalhadas produzidas pelo Kwant foram usadas para calcular $|\psi(E)|^2$ nos sítios da cavidade. Foram gerados nove mapas para entrada pela esquerda e nove mapas para entrada pela direita.

Figura:

![Densidades locais do transporte](../figures/quantum_transport_density_maps.png)

### Corrente local

A corrente foi calculada nos enlaces da lattice com `kwant.operator.Current` e agregada em uma grade espacial para produzir setas normalizadas.

Figura:

![Mapa de fluxo da corrente quântica](../figures/quantum_transport_current_flow.png)

## Figuras do transporte

![Espectro de transmissão, canais, Fano e unitividade](../figures/quantum_transport_spectrum.png)

![Fator de Fano bidirecional](../figures/fano_transport.png)

## Conclusão da entrega

O estudo realizado permite afirmar que:

1. a matriz de espalhamento foi unitária dentro da precisão numérica;
2. a transmissão foi praticamente recíproca;
3. o número de modos propagantes ficou entre 3 e 6;
4. o Fano médio ficou próximo de $0.25$;
5. densidade e corrente foram calculadas para as duas entradas.

### Conclusão física

A cavidade aberta realiza transporte coerente por um conjunto finito de canais laterais. A unitatividade de $S(E)$ confirma que os fluxos incidente e emergente são conservados no modelo, enquanto a recíproca $T_{LR}\approx T_{RL}$ indica que, em cada energia calculada, os dois sentidos laterais apresentam a mesma probabilidade global de transmissão.

A transmissão média $T\approx2.264$ resulta da superposição de caminhos quânticos dentro da cavidade e varia com a energia à medida que os canais propagantes e as interferências de espalhamento mudam. O Fano $F(E)$ mede a fração de ruído associada à partição dos canais transmitidos. Sua média, $0.262013$, é próxima de $0.25$, mas o intervalo amplo de $0.044576$ a $0.704287$ mostra forte dependência energética e não pode ser resumido apenas pela média.

Os mapas de densidade mostram como a probabilidade se distribui espacialmente para entradas pela esquerda e pela direita. Os mapas de corrente mostram que o fluxo não é uniforme e permitem verificar visualmente os caminhos dominantes e os redirecionamentos locais induzidos pela geometria. Como os dois observáveis vêm da mesma função de onda espalhada, eles descrevem conjuntamente a distribuição de probabilidade e o transporte nela produzido.

Fisicamente, os resultados são consistentes com uma cavidade lateral aberta em que interferência quântica, número variável de modos e geometria deformada produzem transmissão energética complexa e ruído de transmissão finito. Esta entrega demonstra transporte coerente, reciprocidade numérica, conservação e sensibilidade espacial ao terminal incidente. Não demonstra, por si só, caos quântico clássico ou quântico: não foram calculados neste repositório mapas de Poincaré, expoentes de Lyapunov, estatísticas espectrais fechadas, cicatrizes, atrasos de Smith ou ensemble RMT.

Assim, a conclusão física deste projeto é limitada aos efeitos verificáveis no sistema tight-binding lateral: espalhamento coerente em dois leads, transmissão recíproca, ruído caracterizado pelo Fano e distribuição espacial de probabilidade e fluxo. A aproximação do Fano médio a $0.25$ é uma evidência auxiliar, não uma prova isolada de dinâmica caótica.
