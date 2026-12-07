# Checklist do projeto Quantum Transport Quantum Pool

Legenda: [x] concluído, [ ] aberto, [~] em andamento.

## Configuração

- [x] Confirmar a estrutura do repositório.
- [x] Criar scripts, dados, notebooks e figuras.
- [x] Disponibilizar o ambiente Conda `Tconda`.
- [x] Instalar Kwant no ambiente `Tconda`.
- [x] Configurar o VS Code para usar `Tconda`.

## Geometria principal

- [x] Construir o contorno deformado.
- [x] Converter o contorno em máscara $120\times120$.
- [x] Definir exatamente dois terminais conforme `figures/geometry_comparison.svg`.
- [x] Projetar os terminais sobre a fronteira da máscara.
- [x] Salvar geometria em `data/geometries.npz`.

## Terminais e transporte

- [x] Definir um lead esquerdo fonte e um lead direito aterramento.
- [x] Usar largura finita igual nos dois leads.
- [x] Implementar transmissões $T_{mn}(E)$ com matriz $2\times2$.
- [x] Implementar condutâncias entre os dois terminais.
- [x] Salvar transporte em `data/deformed.npz`.
- [x] Calcular observáveis integrados dos dois leads.

## Densidade e espectro

- [x] Calcular densidades dos dois terminales injetores.
- [x] Calcular correntes nos links e divergência local.
- [x] Construir o Hamiltoniano fechado e resolver o espectro.
- [x] Implementar desenrolamento espectral completo.
- [x] Separar setores de simetria.

## Validação e documentação

- [x] Regenerar todos os arquivos NPZ com dois terminais.
- [x] Atualizar README e enunciado.
- [~] Atualizar documentação teórica e resultados para dois terminais.
- [ ] Validar convergência física multidimensional.

## Hipóteses

- [x] Testar sensibilidade da densidade a pequenas deformações adicionais.
- [x] Testar sensibilidade das transmissões entre os dois terminais.
- [x] Comparar distribuições de tempo de permanência por quantis e testes não paramétricos.
- [x] Confirmar que irregularidade de condutância não é prova isolada de caos.
