# Results

## Resultado G1 — Geometria bidirecional

- Equação: R6--R9.
- Cálculo: `scripts/build_geometries.py`.
- Dados: `data/geometries.npz`.
- Figura: `figures/geometry_comparison.png`.
- Figura SVG: `figures/geometry_comparison.svg`.

A geometria contém exatamente dois terminais, um à esquerda e outro à direita. Os metadados identificam o terminal esquerdo como fonte e o terminal direito como aterramento.

## Resultado T1 — Transporte bidirecional

- Equações: R12--R15.
- Cálculo: `scripts/calculate_transport.py`.
- Dados: `data/deformed.npz`.
- Matriz: transmissões $(37,2,2)$.
- Modos: `mode_counts` com forma $(37,2)$.

Existe um único par distinto entre os dois terminais. A transmissão mede diretamente a propagação entre fonte e aterramento.

## Resultado L1 — Densidade e corrente

- Equações: R16--R22.
- Cálculo: `scripts/calculate_local.py`.
- Dados: `data/local_deformed.npz`.
- Densidades: forma $(2,N_{sítios})$.
- Correntes: forma $(2,N_{links})$.

Os dois mapas correspondem aos dois terminais injetores possíveis.

## Resultado F2 — Fator de Fano bidirecional

- Equação: R15a.
- Cálculo: `scripts/calculate_fano.py`.
- Dados: `data/fano.npz`.
- Plotagem: `notebooks/plot_fano.ipynb`.

Neste modelo, o bloco $t$ contém somente o canal entre o terminal fonte esquerdo e o terminal aterramento direito.

## Resultado C1 — Convergência e unitividade

- Equações: R13--R15.
- Cálculo: `scripts/validate_convergence.py`.
- Dados: `data/convergence_validation.npz`.
- Resoluções: $80$, $120$, $160$, $200$ e $240$.

Os resultados devem ser interpretados separando erro numérico da matriz S de convergência física da transmissão.

## Resultado Q1 — Diagnóstico atual de caos quântico

- Equações: R23--R27.
- Cálculo: `scripts/calculate_quantum_chaos.py`.
- Dados: `data/quantum_chaos_indicators.npz`.

A classificação atual permanece inconclusiva até que sejam implementados desenrolamento espectral, separação de simetrias e convergência multidimensional. Os indicadores disponíveis são complementares e não provam caos clássico isoladamente.
