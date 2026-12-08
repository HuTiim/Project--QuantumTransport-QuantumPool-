# Checklist do projeto Quantum Transport Quantum Pool

Legenda: [x] concluído, [ ] aberto, [~] em andamento.

## Configuração

- [x] Confirmar a estrutura do repositório.
- [x] Disponibilizar o ambiente Conda `Tconda`.
- [x] Instalar Kwant no ambiente `Tconda`.
- [x] Configurar o VS Code para usar `Tconda`.
- [x] Separar cálculo numérico em scripts e plotagem em notebooks.

## Geometria principal

- [x] Ler a geometria física de `figures/inomeado.svg`.
- [x] Representar o interior branco como cavidade fechada.
- [x] Preservar o contorno preto como fronteira da máscara.
- [x] Converter a geometria em uma lattice de $100\times100$.
- [x] Definir os dois terminais laterais azuis do SVG.
- [x] Projetar o terminal esquerdo sobre a fronteira lateral esquerda.
- [x] Projetar o terminal direito sobre a fronteira lateral direita.
- [x] Construir os leads horizontais semi-infinitos de fora para dentro.
- [x] Salvar a geometria em `data/svg_geometries.npz`.

## Visualização Kwant

- [x] Construir o `kwant.Builder` para os sítios internos.
- [x] Adicionar os dois leads externos ao sistema.
- [x] Visualizar sítios, hoppings e terminais no notebook.
- [x] Destacar os sítios da fronteira e os contatos azuis.
- [~] Ajustar a apresentação final da legenda e escalas do gráfico.

## Caos clássico

- [x] Extrair a fronteira da máscara em segmentos.
- [x] Implementar propagação livre com reflexão especular.
- [x] Implementar a seção de Poincaré $(s,p)$.
- [x] Ampliar para 180 trajetórias e até 300 impactos.
- [x] Calcular Lyapunov aproximado.
- [x] Salvar a amostra ampliada em `data/classical_chaos.npz`.
- [~] Refinar a fronteira contínua para convergência geométrica.
- [~] Validar Lyapunov em múltiplas discretizações.

## Espectro quântico e cicatrizes

- [x] Construir o Hamiltoniano tight-binding fechado.
- [x] Resolver 1200 estados próprios auxiliares.
- [x] Desenrolar o espectro e calcular 916 razões.
- [x] Comparar com referências Poisson e GOE por KS.
- [x] Implementar ranking R37 de candidatos a cicatrizes.
- [x] Salvar o espectro em `data/quantum_scar_spectrum.npz`.
- [~] Validar o desenrolamento por diferentes graus e frações de borda.
- [ ] Separar setores de simetria antes da conclusão espectral.
- [ ] Associar cicatrizes a órbitas clássicas periódicas específicas.

## Transporte quântico lateral

- [x] Construir os dois leads Kwant horizontais semi-infinitos.
- [x] Calcular transmissão esquerda→direita e direita→esquerda.
- [x] Calcular o número de modos por terminal e energia.
- [x] Calcular densidades laterais dos dois sentidos de entrada.
- [x] Montar e validar unitividade da matriz S.
- [x] Salvar os resultados em `data/lateral_transport.npz`.
- [x] Criar notebook combinado com transporte, Poincaré e espectro.
- [~] Estender a malha energética e calcular derivada Smith para atraso.

## Conclusão conjunta

- [x] Registrar os sinais clássicos, espectrais e quânticos no Results.
- [~] Considerar caos clássico/quântico definitivo somente após convergência contínua, simetrias e órbitas periódicas.
