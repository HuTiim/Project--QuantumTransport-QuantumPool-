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

A classificação espectral atual está implementada com desenrolamento e separação de setores, mas permanece inconclusiva quanto a caos até a validação multidimensional. Os indicadores disponíveis são complementares e não provam caos clássico isoladamente.

O espectro fechado foi desenrolado por ajuste polinomial cumulativo, com exclusão das bordas, conforme R26a. A geometria disponível possui simetria exata de reflexão vertical; os setores `reflection_y_even` e `reflection_y_odd` foram separados antes do cálculo de espaçamentos e razões. Não existe reflexão horizontal exata nessa máscara.

Na execução ampliada, o espectro completo contém $1325$ níveis fechados. O desenrolamento global produziu razão média $\langle r\rangle=0.4181$, com IC bootstrap 95% de $[0.4018,0.4337]$, permanecendo entre Poisson ($0.3863$) e GOE ($0.5307$). Os setores devem ser interpretados separadamente: o setor par possui $683$ níveis e $\langle r\rangle=0.5008$ com IC $[0.4804,0.5197]$, compatível com repulsão próxima de GOE; o setor ímpar possui $642$ níveis e $\langle r\rangle=0.4170$ com IC $[0.3948,0.4386]$, intermediário. Em testes KS sobre espaçamentos desenrolados, ambos os setores rejeitam Poisson e GOE como descrições perfeitas, por isso a amostra não permite afirmar caos nem regularidade isoladamente. O resultado conjunto agora oferece evidência multidimensional suficiente para verificar convergência, mas não estabelece uma correspondência GOE em todos os setores.

## Resultado H1 — Sensibilidade à deformação

- Equações: R28--R33.
- Cálculo: `scripts/test_hypotheses.py`.
- Dados: `data/sensitivity_validation.npz`.
- Escalas: $0.00$, $0.25$, $0.50$, $0.75$ e $1.00$.
- Energia: $E/t\in[-1.8,1.8]$, com 37 pontos e passo da matriz de Smith $\Delta E=0.02$.

A comparação contra a escala $0.00$ mostrou sensibilidade média relativa da transmissão cruzada esquerda→direita de $76.8\%$, $56.7\%$, $59.5\%$ e $67.7\%$ para deformações $0.25$, $0.50$, $0.75$ e $1.00$, respectivamente. Os mapas de densidade tiveram variações médias relativas de $54.9\%$, $55.2\%$, $59.1\%$ e $66.5\%$. As mudanças médias da iniquidade foram pequenas, da ordem de $10^{-4}$, mas variam por energia.

Os tempos de Wigner finitos variaram com a escala; o cálculo válido ocorreu em 31, 35, 34 e 34 pontos para as escalas 0.25, 0.50, 0.75 e 1.00. Portanto, a hipótese de sensibilidade da transmissão e densidade é suportada pelo modelo numérico, enquanto a iniquidade não mostrou sensibilidade forte média. A irregularidade observada continua não sendo prova isolada de caos clássico ou quântico.

Os tempos finitos de Wigner exibiram diferenças entre as escalas: medianas de $7.156$ ($0.00$), $0.603$ ($0.25$), $4.376$ ($0.50$), $3.977$ ($0.75$) e $8.863$ ($1.00$). O teste Kruskal-Wallis global resultou em $H=15.417$ e $p=0.00391$, rejeitando a igualdade das distribuições ao nível usual de 5%. Os testes KS contra a referência resultaram em diferenças significativas para $0.25$ ($p=0.00159$) e $0.75$ ($p=0.03768$), enquanto $0.50$ ($p=0.06255$) e $1.00$ ($p=0.27283$) não foram significativos. Esses resultados sugerem sensibilidade da permanência à deformação, mas não identificam caos clássico nem quântico isoladamente.
