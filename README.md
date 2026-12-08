# Quantum Transport Quantum Pool

## Geometria atual

O sistema é derivado de `figures/inomeado.svg`:

- região branca: cavidade bilhar quântica;
- contorno preto: fronteira rígida;
- retângulos azuis: dois contatos horizontais;
- terminal esquerdo: lead externo semi-infinito horizontal;
- terminal direito: lead externo semi-infinito horizontal;
- lattice atual: $100\times100$;
- sítios internos atuais: 2344.

Os leads crescem para fora da cavidade: o esquerdo em $-x$ e o direito em $+x$.

## Dados

- `data/svg_geometries.npz`: máscara e interfaces laterais.
- `data/classical_chaos.npz`: Poincaré clássico e Lyapunov aproximado.
- `data/quantum_scar_spectrum.npz`: espectro fechado, razões espectrais e candidatos a cicatrizes.

## Scripts

- `scripts/build_svg_geometries.py`: máscara $100\times100$ e contatos laterais.
- `scripts/calculate_classical_chaos.py`: propagação especular, Poincaré e Lyapunov aproximado.
- `scripts/calculate_quantum_scar_spectrum.py`: espectro fechado, desenrolamento, razões e cicatrizes.
- `scripts/calculate_lateral_transport.py`: transmissão, modos, matriz S e densidades.

## Notebooks

- `notebooks/plot_svg_geometry.ipynb`: geometria Kwant e leads horizontais externos.
- `notebooks/plot_classical_quantum_chaos.ipynb`: Poincaré, estatística espectral e mapas candidatos a cicatrizes.
- `notebooks/plot_complete_chaos_transport.ipynb`: visão conjunta de transporte, Poincaré, espectro e cicatrizes.

## Documentação

- [Problem.md](./DOCS/Problem.md): enunciado atual e metodologia.
- [Report.md](./DOCS/Report.md): formalismo e equações R1--R37.
- [Results.md](./DOCS/Results.md): resultados preliminares e rastreabilidade.
- [checklist.md](./checklist.md): tarefas concluídas e etapas abertas.

Os resultados de caos são exploratórios. Poincaré, Lyapunov, estatística espectral e cicatrizes são evidências complementares e não isoladamente suficientes para uma conclusão definitiva.

## Transporte lateral Kwant

- `data/lateral_transport.npz`: dados de 37 energias em $E/t\in[-1.8,1.8]$.
- Erro máximo de unitividade: $2.538\times10^{-12}$.