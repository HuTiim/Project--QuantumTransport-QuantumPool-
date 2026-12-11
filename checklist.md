# Checklist da entrega

## Concluído

- [x] Ler a geometria do SVG.
- [x] Construir a máscara $100\times100$.
- [x] Obter 2344 sítios internos.
- [x] Definir contatos laterais esquerdo e direito.
- [x] Construir os dois leads horizontais semi-infinitos em Kwant.
- [x] Calcular a matriz $S(E)$ em 401 energias.
- [x] Calcular transmissão LR e RL.
- [x] Calcular os modos propagantes por `num_propagating`.
- [x] Validar unitatividade da matriz $S$.
- [x] Calcular $F_{LR}$, $F_{RL}$ e $F_{sym}$.
- [x] Representar a média $F=0.262013$ por linha tracejada.
- [x] Calcular densidade local para entrada pela esquerda e pela direita.
- [x] Calcular corrente nos enlaces em nove energias representativas.
- [x] Gerar mapas de densidade e fluxo.
- [x] Salvar os dados em `data/svg_geometries.npz`, `data/fano_transport.npz` e `data/quantum_transport.npz`.
- [x] Gerar o notebook `notebooks/plot_fano.ipynb`.
- [x] Atualizar esta documentação.

## Não realizado neste repositório

Os seguintes itens não aparecem em scripts, dados ou notebooks desta entrega e não foram registrados como resultados realizados:

- [ ] Poincaré clássico.
- [ ] Lyapunov clássico.
- [ ] espectro fechado completo ou estatística espectral;
- [ ] cicatrizes ou órbitas periódicas;
- [ ] análise RMT por ensemble;
- [ ] atraso Wigner–Smith;
- [ ] ressonâncias;
- [ ] estudo de campo magnético;
- [ ] refinamento de grade G=520 ou G=600;
- [ ] controle retangular;
- [ ] Weyl fractal;
- [ ] Husimi.

## Estado final

A entrega atual está concluída no âmbito do transporte quântico lateral implementado. A unidade da matriz $S$ foi confirmada dentro de $1.535\times10^{-12}$.

O Fano médio aproxima-se de $0.25$, mas não é uma prova isolada de caos quântico.
