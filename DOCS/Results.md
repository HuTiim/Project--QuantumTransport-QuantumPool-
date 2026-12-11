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

Não foi realizado neste repositório um cálculo clássico de Poincaré, Lyapunov, espectro fechado estatístico, cicatrizes, ensemble RMT, atraso Wigner–Smith, ressonâncias, Weyl fractal, Husimi ou controle retangular. Portanto, esses temas não são apresentados como resultados deste projeto.
