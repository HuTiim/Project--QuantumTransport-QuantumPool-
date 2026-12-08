# Results

## Resultado G1 — Geometria lateral de `inomeado.svg`

- Equações: R6--R9.
- Cálculo: `scripts/build_svg_geometries.py`.
- Dados: `data/svg_geometries.npz`.
- Plotagem: `notebooks/plot_svg_geometry.ipynb`.
- Grade: $100\times100$.
- Sítios internos: 2344.
- Contato lateral esquerdo: 6 sítios na execução atual.
- Contato lateral direito: 6 sítios na execução atual.

O interior branco da geometria SVG é rasterizado como cavidade. Os retângulos azuis são projetados sobre as laterais esquerda e direita e os leads horizontais crescem para fora da cavidade.

## Resultado Q2 — Seção de Poincaré e cicatrizes iniciais

- Equações: R34--R37.
- Cálculo clássico: `scripts/calculate_classical_chaos.py`.
- Cálculo espectral: `scripts/calculate_quantum_scar_spectrum.py`.
- Dados: `data/classical_chaos.npz`, `data/quantum_scar_spectrum.npz`.
- Plotagem: `notebooks/plot_classical_quantum_chaos.ipynb`.
- Semente clássica: 20261208; 60 trajetórias com até 180 impactos.
- Espectro fechado: 500 estados resolvidos pelo Hamiltoniano tight-binding.

A seção de Poincaré contém 10080 impactos válidos. O expoente médio aproximado foi $\lambda=3.9707$, mas continua dependente da discretização e da renormalização. O espectro desenrolado contém 498 razões; a média foi $\langle r_{NNS}\rangle=0.386$ e o desvio padrão foi $0.268$.

Os estados classificados pelo indicador R37 são candidatos a cicatrizes. Esta etapa não demonstra caos clássico ou quântico isoladamente.

## Resultado T2 — Transporte lateral Kwant

- Equações: R10--R22.
- Cálculo: `scripts/calculate_lateral_transport.py`.
- Dados: `data/lateral_transport.npz`.
- Notebook: `notebooks/plot_complete_chaos_transport.ipynb`.
- Grade: $100\times100$.
- Energia: $E/t\in[-1.8,1.8]$, com 37 pontos.

A transmissão cruzada esquerda→direita e direita→esquerda possui média $2.1685$, máximo $3.1447$ e 37 valores calculados. Os dois sentidos são praticamente recíprocos. O número de modos variou de 6 a 12 por lead na faixa energética.

O erro máximo de unitividade foi $2.538\times10^{-12}$, compatível com conservação da matriz S no esquema numérico adotado. Os mapas laterais de densidade foram calculados para os dois sentidos de entrada.

## Resultado clássico-quântico final

A seção de Poincaré contém 50700 impactos de 180 trajetórias com até 300 colisões. O Lyapunov médio aproximado é $\lambda=4.6070$.

O espectro fechado contém 1200 estados e 916 razões desenroladas. A média das razões foi $\langle r_{NNS}\rangle=0.37451$. Contra Poisson, o teste KS teve $p=3.5817\times10^{-112}$; contra GOE, $p=2.4045\times10^{-238}$.

Ambas as referências simples são rejeitadas nesta amostra, mas isso não estabelece GOE nem caos por si só. Os mapas candidatos a cicatrizes mostram estruturas localizadas em bandas laterais; a associação definitiva depende de órbitas periódicas clássicas no mesmo contorno.

Conclusão: o sistema apresenta evidências multidimensionais compatíveis com transporte complexo, dispersão clássica e concentração quântica, mas uma classificação definitiva exige convergência da fronteira, setores de simetria e ampliação espectral no modelo lateral.
