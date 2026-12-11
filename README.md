# Quantum Transport Quantum Pool

## Entrega realizada

Este repositório contém o estudo numérico da geometria lateral de `figures/inomeado.svg` no modelo tight-binding com dois leads horizontais semi-infinitos.

A entrega atual inclui:

- máscara da cavidade em lattice $100\times100$;
- sistema aberto construído em Kwant;
- transmissão $T(E)$ esquerda→direita e direita→esquerda;
- canais propagantes por terminal;
- fator de Fano bidirecional;
- densidade local das funções de onda espalhadas;
- corrente nos enlaces da lattice;
- validação da unitatividade da matriz $S$.

## Estrutura disponível

- `scripts/build_svg_geometries.py`: converte o SVG em máscara e seleciona os contatos.
- `scripts/calculate_fano.py`: calcula o Fano bidirecional em uma varredura energética.
- `scripts/calculate_quantum_transport.py`: calcula matriz $S$, transmissão, modos, densidade e corrente.
- `notebooks/plot_svg_geometry.ipynb`: visualiza a geometria e os leads.
- `notebooks/plot_fano.ipynb`: visualiza transporte, Fano, densidade e fluxo.
- `data/svg_geometries.npz`: máscara e coordenadas dos contatos.
- `data/fano_transport.npz`: dados da varredura do Fano.
- `data/quantum_transport.npz`: dados completos de transporte, densidade e corrente.

## Resultados numéricos da entrega

- Grade: $100\times100$, 2344 sítios internos.
- Energia: $E/t\in[-1.8,1.8]$, com 401 pontos.
- Canais propagantes: de 3 a 6 por terminal.
- Transmissão média LR/RL: $2.263742$.
- Fano simétrico médio: $0.262013$.
- Intervalo do Fano simétrico: $0.044576$–$0.704287$.
- Erro máximo de unitividade: $1.535\times10^{-12}$.
- Mapas locais: nove energias representativas em cada direção de entrada.

A proximidade da média do Fano com $0.25$ é uma evidência auxiliar compatível com uma referência RMT simples. Ela não prova caos quântico isoladamente.

## Figuras disponíveis

- `figures/quantum_transport_spectrum.png`
- `figures/quantum_transport_density_maps.png`
- `figures/quantum_transport_current_flow.png`
- `figures/fano_transport.png`
- `figures/inomeado.svg`

## Reprodutibilidade

No ambiente Conda `Tconda`:

```bash
conda run -n Tconda python scripts/build_svg_geometries.py
conda run -n Tconda python scripts/calculate_fano.py --energies 401
conda run -n Tconda python scripts/calculate_quantum_transport.py --energies 401 --map-count 9
```

Em seguida, execute `notebooks/plot_fano.ipynb` e `notebooks/plot_svg_geometry.ipynb` para visualização.

## Documentação

- [Problem.md](./DOCS/Problem.md): problema e metodologia efetivamente implementada.
- [Report.md](./DOCS/Report.md): formalismo e equações.
- [Results.md](./DOCS/Results.md): resultados rastreáveis desta entrega.
- [checklist.md](./checklist.md): estado da entrega atual.