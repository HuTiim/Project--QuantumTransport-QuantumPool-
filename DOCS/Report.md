# Report: transporte quântico em bilhares abertos

## Nota sobre o alcance desta entrega

Este documento contém formalismo teórico geral. Nem todas as equações descritas abaixo foram implementadas no repositório atual.

As implementações disponíveis são a geometria lateral, o sistema aberto Kwant, $S(E)$, transmissão, modos propagantes, Fano, densidade local e corrente nos enlaces. Poincaré, Lyapunov, espectro fechado estatístico, cicatrizes, ensemble RMT, atraso Smith, ressonâncias, Weyl fractal e Husimi não devem ser apresentados como resultados desta entrega.

## 1. Objetivo e organização deste documento

Este relatório estabelece o formalismo teórico, as premissas, os observáveis e o plano metodológico do projeto **Quantum Transport Quantum Pool**. Ele serve como referência estável para os scripts de cálculo e os notebooks de visualização.

A função das equações é dupla: fornecer a definição física de cada quantidade e permitir que resultados numéricos sejam reproduzidos e rastreados. Todas as fórmulas recebem um identificador permanente na forma `(Rk)`. A implementação deve utilizar esses identificadores nas docstrings e na documentação dos resultados.

Este documento não apresenta resultados experimentais ou numéricos ainda não obtidos. Ele delimita o que poderá ser calculado sem confundir hipóteses com conclusões.

## 2. Sistema físico

A cavidade aberta é acoplada a exatamente dois terminais semi-infinitos horizontais: um terminal esquerdo e um terminal direito, derivados dos retângulos azuis de `figures/inomeado.svg`.

A matriz de espalhamento tem índices $m,n\in\{1,2\}$. Os pares relevantes são apenas $T_{12}$ e $T_{21}$.

### 2.1 Cavidade quântica aberta

A cavidade é a região branca bidimensional de `figures/inomeado.svg`, confinada pelo contorno preto. Ela está conectada a exatamente dois terminais horizontais semi-infinitos, um à esquerda e outro à direita. A implementação atual utiliza uma lattice quadrada fixa de $100\times100$ obtida por `scripts/build_svg_geometries.py`. O interior da cavidade contém atualmente 2344 sítios. Os dados são preservados em `data/svg_geometries.npz`.

O estudo utiliza exclusivamente uma cavidade deformada. Não existe geometria regular comparativa neste projeto.

A deformação deve ser introduzida sem alterar significativamente:

- o tamanho efetivo da cavidade;
- a posição relativa dos dois terminais;
- a largura dos terminais;
- o hopping da lattice;
- o intervalo de energia e a discretização.

### Limite de validade

A lattice quadrada representa apenas aproximadamente uma geometria contínua. Quanto menor $a$ e maior a quantidade de sítios, melhor o contorno deformado é resolvido. O contorno e os dois terminais devem ser verificados visualmente.

## 3. Modelo tight-binding

### Equação R1 — Hamiltoniano da cavidade

O sistema é descrito pela rede quadrada através do Hamiltoniano

$$
H=\sum_i \epsilon_i c_i^\dagger c_i
-t\sum_{\langle i,j\rangle}
\left(c_i^\dagger c_j+c_j^\dagger c_i\right),
\tag{R1}
$$

onde:

- $c_i^\dagger$ cria uma partícula no sítio $i$;
- $c_i$ remove uma partícula do sítio $i$;
- $\epsilon_i$ é a energia local do sítio;
- $t>0$ é o hopping entre sítios primeiros vizinhos;
- $\langle i,j\rangle$ indica pares não orientados da lattice;
- $i,j$ são posições discretas em unidades da constante da lattice.

Para uma cavidade não perturbada, tomamos $\epsilon_i=0$ dentro da região fechada. O sinal negativo do hopping implica que o estado de menor energia de uma rede infinita corresponde ao fundo da banda. Alterações locais de $\epsilon_i$ podem representar potenciais ou deformações futuras, mas não são necessárias na primeira implementação.

O formalismo continua de segunda quantização, porém os cálculos numéricos podem usar a matriz de hopping em primeira quantização:

$$
[H_{ij}] =
\begin{cases}
\epsilon_i, & i=j,\\
-t, & i\text{ e }j\text{ são primeiros vizinhos},\\
0, & \text{demais pares}.
\end{cases}
\tag{R2}
$$

Os zeros fora dos pares de vizinhos são responsáveis pela estrutura esparsa da matriz. Essa estrutura permite trabalhar com cavidades maiores sem armazenar integralmente uma matriz densa.

### Limite de validade

A lattice quadrada representa apenas aproximadamente uma geometria contínua. Quanto menor $a$ e maior a quantidade de sítios, melhor o contorno deformado é resolvido. O contorno e os dois terminais devem ser verificados visualmente.

## 4. Geometria da cavidade

### 4.1 Contorno principal

A cavidade principal é o contorno preto arredondado presente em `figures/inomeado.svg`. A região branca limitada por esse contorno define $\Omega$ na Eq. R7. Os dois retângulos azuis não pertencem à cavidade fechada.

### Equação R6 — Contorno da geometria SVG

O contorno atual é o contorno preto de `figures/inomeado.svg`, representado na lattice pela função binária

$$
M(x,y)=\begin{cases}
1,&(x,y)\in\Omega_{\mathrm{branca}},\\
0,&(x,y)\notin\Omega_{\mathrm{branca}},
\end{cases}
\tag{R6}
$$

onde $\Omega_{\mathrm{branca}}$ é a região interna limitada pelo contorno preto. Os retângulos azuis não fazem parte da cavidade fechada e são usados apenas para definir interfaces laterais.

### 4.2 Conversão para sítios da lattice

Após a definição do contorno, um sítio $i=(m,n)$ pertence à cavidade quando

$$
(m,n)\in\Omega
\quad\Longleftrightarrow\quad
(m,n)\text{ está no interior da região fechada}.
\tag{R7}
$$

Se o contorno estiver definido por uma sequência de vértices $(x_k,y_k)$, o teste de ponto-em-polígono determina quais sítios da lattice estão contidos em $\Omega$.

A discretização atual preserva uma lattice quadrada fixa de tamanho $100\times100$. A máscara tem 2344 sítios internos e dois conjuntos laterais de sítios de acoplamento. Os metadados são registrados em `data/svg_geometries.npz`.

### 4.3 Posicionamento dos terminais

Existem dois contatos horizontais azuis em `figures/inomeado.svg`: um à extremidade lateral esquerda e outro à extremidade lateral direita. A faixa esquerda é acoplada à fronteira lateral esquerda por um lead de translational symmetry $(d_x,0)$ com $d_x<0$; a faixa direita usa $d_x>0$. Assim, ambos os leads crescem para fora da cavidade e seus canais propagam de fora para dentro no sentido normal às interfaces laterais.

## 5. Banda do lead e modos propagantes

Convenção elétrica: o lead lateral esquerdo é fonte e o lead lateral direito é aterramento. Essa classificação e os arrays `left_sites`/`right_sites` são registrados em `data/svg_geometries.npz`.

### Equação R10 — Dispersão da lattice quadrada

Um lead quadrado infinito com hopping $-t$ possui a banda:

$$
E(k_x,k_y)=\epsilon_L
-2t\cos(k_xa)-2t\cos(k_ya).
\tag{R10}
$$

Os valores $k_x,k_y$ são vetores de onda medidos em unidades $1/a$. Para $\epsilon_L=0$, a banda se estende aproximadamente de $-4t$ a $+4t$.

Na presença de confinamento transversal, os modos do lead podem ser obtidos resolvendo

$$
H_L(q)\chi_
u(q)=E\chi_
u(q).
\tag{R11}
$$

Aquantidade $q$ é o vetor de onda longitudinal. O índice $\nu$ identifica o modo transversal. O modo é propagante quando existe uma solução real para $q$. Modos evanescentes possuem $q$ complexo e não contribuem diretamente ao transporte em $T$ no regime aberto.

O intervalo energético usado deverá ser restrito a uma região em que:

- pelo menos um modo esteja propagante;
- o número de modos seja conhecido;
- nenhum terminal esteja fora da faixa de condução;
- a comparação entre geometrias use exatamente a mesma faixa.

Isso pode ser verificado observando o espectro dos leads ou o número de canais propagantes calculado pelo Kwant.

### Equação R12 — Barreira de tunelamento no lead de entrada

Para representar uma barreira ajustável no acoplamento de entrada, define-se o parâmetro positivo $\alpha$ no hopping efetivo do lead esquerdo:

$$
t_{in}(\alpha)=-\alpha, \qquad t_{out}=-1.
\tag{R12}
$$

Aqui, $\alpha=1$ corresponde ao acoplamento uniforme original. Valores $0<\alpha<1$ reduzem o acoplamento entre a cavidade e o lead de entrada; valores $\alpha>1$ o aumentam. O parâmetro deve ser registrado nos metadados `.npz` e varia independentemente da largura do lead.

### Equacao R15a - Fator de Fano bidirecional

Seja $t(E)$ a submatriz de transmissão que leva os canais do lead fonte aos canais do lead aterramento. Com $Q=t^\dagger t$, o fator de Fano é

$$
F(E)=\frac{\operatorname{Tr}[Q(1-Q)]}{\operatorname{Tr}(Q)}.
\tag{R15a}
$$

O denominador é a transmissão total entre os dois terminais.

Para comparar os dois sentidos do sistema bidirecional, pode-se calcular $F_{12}(E)$ e $F_{21}(E)$ a partir das submatrizes $t_{12}$ e $t_{21}$ e registrar sua média simétrica

$$
F_{\rm sym}(E)=\frac{F_{12}(E)+F_{21}(E)}{2},
\tag{R15b}
$$

sendo $t_{mn}$ a submatriz que leva canais do lead $n$ ao lead $m$. Oscilações de $F(E)$ ou aproximação estatística a referências universais são evidências auxiliares de caos quântico aberto. O fator isolado não identifica caos, pois depende do número de modos, do acoplamento dos contatos e da região espectral analisada.

## 6. Matriz de espalhamento

### Equação R12 — Função de Green

A resposta de espalhamento da cavidade é obtida pela matriz de Green retardo-avançado:

$$
G^r(E)=
\left[E-H_c-\sum_m\Sigma_m^r(E)+i0^+\right]^{-1},
\tag{R12}
$$

onde:

- $H_c$ é o Hamiltoniano da cavidade e dos acoplamentos internos;
- $\Sigma_m^r(E)$ é a autocarreira retardo do terminal $m$;
- $i0^+$ representa o limite retardo adequado;
- $G^r(E)$ contém o estado propagado pela excitação em uma dada energia.

A autocarreira incorpora o fato de que o lead é semi-infinito. Ela tem parte imaginária associada ao escape da cavidade para os contatos.

### Equação R13 — Matriz de espalhamento

A matriz de espalhamento combina os dois canais dos terminais:

$$
S(E)=\left[S_{mn}(E)\right],\qquad m,n\in\{1,2\},
\tag{R13}
$$

Para canais individuais, $S_{mn}^{\beta\alpha}(E)$ representa a amplitude do estado injetado no canal $\alpha$ do terminal $n$ que emerge no canal $\beta$ do terminal $m$.

Para os dois terminais, o único par distinto é $m=1,n=2$ além da direção reversa.

### Equação R14 — Condutância de Landauer

A transmissão do terminal $n$ para o terminal $m$ é

$$
T_{mn}(E)=
\sum_{\alpha\in n}
\sum_{\beta\in m}
\left|S_{m\beta,n\alpha}(E)\right|^2,
\tag{R14}
$$

com $m\neq n$ para a transmissão entre contatos distintos.

A condutância em temperatura zero é

$$
G_{mn}(E)=G_0T_{mn}(E),
\qquad G_0=\frac{2e^2}{h}
\tag{R15}
$$

para um sistema com spin degenerado. Na implementação sem spin explícito, $G_0$ pode ser usado como fator teórico. Alternativamente, os gráficos podem apresentar $T_{mn}$ ou $G_{mn}/G_0$.

É necessário declarar o tipo de gráfico usado, pois:

- $T$ é adimensional;
- $G/G_0$ coincide numericamente com $T$ quando o modelo ignora degenerescências;
- $G$ possui unidade de condutância quando se inclui $G_0$.

## 7. Densidade local e distribuição espacial

### Equação R16 — Densidade local

A densidade local associada à função de onda $\psi(E)$ é

$$
\rho({\bf r},E)=|\psi({\bf r},E)|^2.
\tag{R16}
$$

Em uma rede discreta,

$$
\rho_i(E)=|\psi_i(E)|^2.
\tag{R17}
$$

A função $\psi$ deve ser obtida pela solução de espalhamento injetada por um terminal específico. Em Kwant, uma função de onda do lead pode ser usada para construir o estado incidentes. Não se deve comparar mapas gerados por fluxos de entrada diferentes sem declarar o terminal de origem.

A densidade representa probabilidade relativa; para fluxo unitário normalizado, ela pode ser comparada entre energias. Seu máximo não identifica isoladamente um estado próprio fechado, pois o sistema aberto possui autoestados quasinormais com largura finita.

### Equação R18 — Densidade integrada por região

Para analisar ergodicidade espacial, a cavidade pode ser dividida em regiões $A_k$. A densidade integrada é

$$
P_k(E)=\frac{\sum_{i\in A_k}\rho_i(E)}
{\sum_{i\in\Omega}\rho_i(E)}.
\tag{R18}
$$

Se a distribuição fosse uniformemente ergódica em uma região estável, as frações $P_k$ tenderiam a acompanhar a área relativa da região. Desvios podem indicar concentração, canais preferenciais ou estados quase localizados. Porém, a escolha das regiões afeta o resultado e deve ser registrada.

### Equação R19 — Índice de iniquidade espacial

Uma medida simples de concentração é

$$
I(E)=\frac{\sum_i \rho_i(E)^2}
{\left(\sum_i\rho_i(E)\right)^2}.
\tag{R19}
$$

Uma distribuição concentrada em poucos sítios pode produzir $I$ maior. Uma distribuição distribuída em mais sítios tende a diminuir $I$.

Como na rede existem fronteiras, discretização e normalização, a interpretação deve ser comparativa entre geometrias com o mesmo $N$ efetivo e sem alterações arbitrárias da escala.

## 8. Corrente local

### Equação R20 — Operador de corrente em um link

Para um hopping do sítio $j$ para o sítio $i$, a corrente de probabilidade é

$$
J_{ij}
=
\frac{2}{\hbar}\operatorname{Im}
\left(\psi_i^*t_{ij}\psi_j\right).
\tag{R20}
$$

Na lattice quadrada, o valor de $t_{ij}$ é $-t$ para links reais. Como o sinal global pode depender da convenção adotada pelo Kwant, o plano inicial de visualização deve usar setas normalizadas ou vetores projetados pela média dos links.

A continuidade local é expressa por

$$
\sum_j J_{ij}=0
\tag{R21}
$$

para um sítio interno na ausência de fontes, dissipação ou acoplamentos não unitários. Esse balanço permite verificar se o cálculo apresenta fluxo conservado.

### Equação R22 — Corrente integrada

A corrente que atravessa uma superfície transversal $C$ é

$$
I_C(E)=\sum_{i\in C^-}\sum_{j\in C^+}J_{ij}(E).
\tag{R22}
$$

As interfaces $C^-$ e $C^+$ são definidas à esquerda e à direita da superfície. A corrente integrada deve ser comparada à transmissão calculada pela matriz $S$, permitindo uma verificação cruzada de que a densidade e o fluxo correspondem ao mesmo estado incidente.

## 9. Estados fechados e espectro auxiliar

### Equação R23 — Problema de autovalores fechado

Para uma cavidade sem leads, o espectro satisfaz

$$
H_c\phi_n=E_n\phi_n.
\tag{R23}
$$

Os vetores $\phi_n$ representam estados normados da cavidade fechada:

$$
\sum_i|\phi_n(i)|^2=1.
\tag{R24}
$$

Os espectros fechado e aberto não são idênticos. Os leads deslocam os níveis por meio da autocarreia e acrescentam largura de escape:

$$
E_n^{\rm aberto}
\sim E_n^{\rm fechado}
+\Delta E_n
-i\frac{\Gamma_n}{2}.
\tag{R25}
$$

Assim, o espectro fechado é apenas uma referência auxiliar para compreender a densidade de estados. A ressonância aberta aparece como pico ou oscilações finitas em observáveis de espalhamento.

### Equação R26 — Separação de níveis

As separações consecutivas são

$$
s_n=E_{n+1}-E_n.
\tag{R26}
$$

Para comparar geometrias com diferentes densidades médias de estados, pode-se usar separação não normalizada ou energia normalizada por

$$
r_n=
\frac{
\min(s_n,s_{n+1})
}{
\max(s_n,s_{n+1})
},
\tag{R27}
$$

conhecida como razão de separações consecutivas.

Uma amostra isolada de $s_n$ ou $r_n$ não prova integração ou regularidade clássica. Para um estudo estatístico adequado, devem ser respeitados:

- janela espectral suficiente;
- desenrolamento da densidade média de estados;
- separação de simetrias;
- convergência com a discretização;
- identificação clara da classe de espectro utilizada.

### Equação R26a — Desenrolamento da densidade média

O espectro fechado é desenrolado antes da estatística de separações. Seja $N(E)$ o número cumulativo de níveis dentro de uma janela central. A densidade suavizada é aproximada por

$$
\bar N(E)=\operatorname{Pol}_{k}(E;\{E_n\}),
\qquad
\sigma_n=\bar N(E_{n+1})-\bar N(E_n),
\qquad
s_n=\frac{\sigma_n}{\langle\sigma\rangle},
\tag{R26a}
$$

onde $\langle\sigma\rangle$ é a média dos separações dentro da janela e uma margem das bordas é excluída para reduzir deformação por contorno. O polinômio é ajustado sem usar as bordas espectrais da amostra.

Quando há uma reflexão espacial exata, o Hamiltoniano deve ser diagonalizado separadamente nos subespaços par e ímpar antes da aplicação de R26a. Misturar setores de simetria cria níveis aparentes mais próximos de Poisson e invalida a interpretação direta da repulsão.

## 10. Tempo de permanência

### Equação R28 — Matriz de Smith

O tempo de permanência pode ser definido pela matriz de Smith:

$$
Q(E)
=-i\hbar S^\dagger(E)
\frac{dS(E)}{dE},
\tag{R28}
$$

cuja parte dos Wigner associados ao atraso é

$$
\tau_W(E)
=\frac{1}{N_{\rm ch}}
\operatorname{Tr}Q(E),
\tag{R29}
$$

onde $N_{\rm ch}$ é o número total de canais abertos.

A matriz $Q$ é hermitiana em condições adequadas, e seus autovalores representam tempos de permanência associados aos modos próprios de delay. Uma aproximação numérica exige derivada de $S$ em uma malha suficientemente fina:

$$
\frac{dS}{dE}
\approx
\frac{S(E+\Delta E)-S(E-\Delta E)}{2\Delta E}.
\tag{R30}
$$

Os resultados dependem do tamanho de $\Delta E$ e da suavidade dos dados. O valor do passo deverá ser registrado no `.npz` e comparado com uma variação menor como teste de convergência.

## 11. Suscetibilidade à deformação

### Equação R31 — Variação da condutância

Uma pequena mudança geométrica $\delta\Omega$ pode ser caracterizada por

$$
\Delta G_{mn}(E)
=
G_{mn}^{\rm def}(E)-G_{mn}^{\rm reg}(E).
\tag{R31}
$$

Para quantificar o tamanho relativo da resposta, pode-se usar

$$
\chi_G(E)
=
\frac{|G^{\rm def}(E)-G^{\rm reg}(E)|}
{|G^{\rm reg}(E)|+\epsilon},
\tag{R32}
$$

sendo $\epsilon>0$ uma constante pequena usada para evitar divisão por zero.

### Equação R33 — Variação da densidade

Em diferentes geometrias, o mapa na rede não deve ser comparado diretamente por índice $i$ sem remover diferenças de contorno. Uma medida possível é

$$
D(E)
=
\frac{
\sum_{i\in\Omega_{\rm comp}}
\left|\rho_i^{\rm def}(E)-\rho_i^{\rm reg}(E)
\right|
}
{
\sum_{i\in\Omega_{\rm comp}}
\left(
\rho_i^{\rm def}(E)+\rho_i^{\rm reg}(E)
\right)
},
\tag{R33}
$$

onde $\Omega_{\rm comp}$ é a região interna comum ou uma região normalizada definida antes da comparação.

O mapa pode ser interpolado em coordenadas normalizadas para uma resolução comum. Todas as normalizações devem ser descritas no notebook ou no arquivo `.npz`.

## 12. Indicadores de caos quântico

A deformação de um bilhar pode transformar trajetórias clássicas estáveis em trajetórias caóticas. Em sistemas quânticos abertos, não existe uma trajetória única que demonstre caos. Os indicadores abaixo devem ser interpretados como evidências complementares.

### 12.1 Sensibilidade à energia e à geometria

Oscilações rápidas e complexas de $G(E)$ podem indicar interferência entre muitos caminhos quânticos. Uma resposta geométrica mais sensível pode surgir da geometria deformada, mas irregularidade na condutância não prova caos.

### 12.2 Ergocidade espacial

A densidade local pode se distribuir de modo semelhante ao comportamento ergódico na região permitida. Em contrapartida, padrões organizados podem sugerir órbitas periódicas ou estados escarceadores. Essas interpretações dependem da resolução e da escolha do estado.

### 12.3 Distribuição espectral

A estatística de separações e razões pode indicar:

- acumulação próxima de Poisson em casos integráveis ou regularidade forte;
- repulsão de níveis em modelos quânticos caóticos compatíveis com ensembles adequados;
- efeitos de simetria ou lacunas de partícula que devem ser removidos antes da análise.

O projeto não deve substituir um cálculo estatístico completo por um único histograma.

### 12.4 Tempo de permanência

Uma distribuição ampla de tempos pode refletir variabilidade de trajetórias e armazenamento parcial das ondas. A distribuição não pode ser usada isoladamente para concluir sobre caos clássico, pois o acoplamento dos terminais e o número de modos afetam fortemente o escape.

### 12.5 Trajetórias clássicas auxiliares

Quando houver geometria correspondente e bola clássica definida, trajetórias no contorno podem auxiliar a interpretação. Elas não serão consideradas uma exigência da etapa inicial se não puderem ser construídas com correspondência direta à lattice.

### Equação R34 — Mapa de Poincaré clássico

Para uma bola rígida refletida no contorno da cavidade, seja $(s_n,p_n)$ o par formado pelo comprimento de arco da fronteira no impacto $n$ e pelo momento tangencial normalizado,

$$
(s_n,p_n),\qquad p_n={\bf v}_n\cdot {\bf t}(s_n),\qquad |{\bf v}_n|=1,
\tag{R34}
$$

onde ${\bf t}(s_n)$ é o vetor tangente unitário no ponto de impacto. Cada impacto sucessivo define o mapa de Poincaré $P(s_n,p_n)=(s_{n+1},p_{n+1})$.

### Equação R35 — Reflexão especular e divergência

Na colisão com um segmento de contorno unitário ${\bf t}$, o vetor normal unitário ${\bf n}$ define a reflexão especular

$$
{\bf v}^{+}={\bf v}^{-}-2({\bf v}^{-}\cdot {\bf n}){\bf n},
\tag{R35}
$$

e o expoente local pode ser estimado pela razão de duas trajetórias próximas,

$$
\lambda_n=\log\left(\frac{\delta_n^+}{\delta_n}\right),
\qquad \lambda=\langle\lambda_n\rangle.
\tag{R36}
$$

### Equação R37 — Indicador de cicatriz espacial

Para um estado próprio fechado $\phi_n$, com densidade $\rho_i=|\phi_n(i)|^2$, o indicador preliminar de concentração pode ser

$$
C_n=\frac{\sum_i\rho_i^2}{(\sum_i\rho_i)^2},
\qquad
I_n=\frac{C_n}{1+\frac{1}{2}|A_n|+\frac{1}{2}|B_n|},
\tag{R37}
$$

onde $A_n$ e $B_n$ são assimetrias esquerda-direita e superior-inferior normalizadas. $I_n$ é apenas um ranqueamento heurístico de candidatos a cicatriz, não uma prova da existência de órbita clássica associada.

## 13. Metodologia numérica

### 13.1 Fluxo de cálculo

O fluxo recomendado é:

1. extrair ou representar o contorno em coordenadas normalizadas;
2. construir uma lattice quadrada em Kwant;
3. selecionar os sítios da cavidade;
4. adicionar hopping e potencial local;
5. acoplar os dois leads semi-infinitos;
6. verificar o número de canais propagantes;

A implementação mínima deve incluir:

- visualização do floco deformado com dois terminais;
- teste de conservação da matriz de espalhamento;
- comparação da corrente integrada com a transmissão;
- mapas de densidade e fluxo para cada um dos dois terminais injetores;
- refinamento qualitativo da lattice;
- análise cautelosa do espectro fechado.

Uma energia representativa pode ser selecionada por um dos seguintes critérios:

- pico identificado em $T_{mn}(E)$;
- mínimo de transmissão;
- mudança rápida da densidade;
- regime com número fixo de modos;
- afinidade com uma ressonância do espectro fechado;
- varredura sistemática indicada por pontos de interesse definidos antes da visualização.

Não é suficiente escolher três valores arbitrários sem declarar o procedimento.

## 14. Produtos visuais mínimos

A entrega atual inclui:

1. figura da cavidade derivada de `inomeado.svg` com os dois leads laterais;
2. máscara 100×100 destacando o interior e os contatos;
3. validação da matriz S e da transmissão entre os dois leads;
4. canais propagantes por terminal;
5. fator de Fano bidirecional;
6. mapas de densidade local para as duas entradas;
7. mapa vetorial da corrente nos enlaces da lattice.

Todos os notebooks devem citar a equação utilizada. Por exemplo:

```python
def density_from_wavefunction(wavefunction):
    """Calcula a densidade local pela Eq. R16 do DOCS/Report.md."""
```

## 15. Limitações da interpretação

Os seguintes pontos devem ser evitados:

- assumir que condutância irregular implica caos clássico;
- comparar mapas sem normalização e sem terminal de entrada explícito;
- confundir espectro fechado com espectro de decaimento aberto;
- usar estatísticas espectrais com amostra pequena;
- alterar simultaneamente geometria, lattice, hoppings e terminal;
- interpretar concentração local como prova de órbita clássica;
- considerar apenas um par de terminais em um sistema de três;
- usar energia arbitrária fora da faixa propagante.

Os resultados são evidências sobre o modelo calculado. Uma declaração sobre caos quântico exige convergência, observáveis complementares e leitura cuidadosa das limitações.

## 16. Critérios de rastreabilidade

Para cada resultado futuro, o registro deve indicar:

- equação correspondente em `DOCS/Report.md`;
- script que realizou o cálculo;
- arquivo `.npz` produzido;
- notebook que realizou a plotagem;
- parâmetros e intervalo de energia;
- geometria regular ou deformada;
- terminal injetor e terminal coletor;
- normalização usada;
- limitações da interpretação.

A estrutura recomendada é:

```text
notebooks/plot_svg_geometry.ipynb
  -> lê data/svg_geometries.npz
  -> visualiza os dois leads laterais

notebooks/plot_fano.ipynb
  -> lê data/fano_transport.npz
  -> lê data/quantum_transport.npz
  -> visualiza transporte, densidade e corrente

scripts/build_svg_geometries.py
  -> gera a máscara 100×100 e os contatos laterais

scripts/calculate_quantum_transport.py
  -> gera matriz S, transmissão, modos, densidade e corrente

scripts/calculate_fano.py
  -> gera o fator de Fano bidirecional
```

## 17. Síntese conceitual

O transporte quântico na cavidade é determinado pela interferência coerente entre todos os caminhos permitidos pelos terminais. A mudança de geometria modifica os caminhos de espalhamento, os estados quasinormais e os padrões espaciais. A condutância revela a resposta global, a densidade mostra a distribuição interna da onda, o fluxo verifica a conservação da probabilidade e o espectro fechado fornece uma referência auxiliar.

Nenhum desses observáveis isoladamente demonstra caos. A conclusão deve ser construída por convergência numérica, unitividade da matriz S, conservação local da corrente e análise consistente entre terminais, energias e indicadores complementares.

### Transporte lateral implementado

A faixa lateral esquerda atua como fonte e a faixa direita como aterramento bidirecional. A implementação usa $H_c$, leads semi-infinitos horizontais e matriz de espalhamento completa. A unitatividade da matriz $S$ é verificada pela norma de $SS^\dagger-I$.

Os observáveis efetivamente registrados são:

- $T_{12}(E)$ e $T_{21}(E)$ em 401 energias;
- número de modos propagantes por terminal, entre 3 e 6;
- densidade local associada às duas direções de entrada;
- corrente nos enlaces da lattice;
- fator de Fano bidirecional;
- erro máximo de unitividade $1.535\times10^{-12}$ na execução atual.

Nota: equações de Poincaré, espectro fechado, órbitas periódicas e outros indicadores posteriores fazem parte do formalismo geral deste documento, mas não possuem produtos calculados nesta entrega. Eles não devem ser citados como resultados do repositório atual.

## 18. Síntese final da implementação

### Equação R39 — Média do Fano na janela estudada

Para uma janela energética discreta $\mathcal E=\{E_k\}$, a média do Fano bidirecional é

$$
\langle F\rangle
=
\frac{1}{|\mathcal E|}
\sum_{E_k\in\mathcal E}
F_{\rm sym}(E_k).
\tag{R39}
$$

Na execução concluída, $|\mathcal E|=401$ e $\langle F\rangle=0.262013$. Esse valor é comparado com a referência RMT simétrica $F=0.25$, mas não substitui análise estatística por ensemble.

### Fluxo final de dados

- `build_svg_geometries.py` gera `svg_geometries.npz`.
- `calculate_quantum_transport.py` gera `quantum_transport.npz`.
- `calculate_fano.py` gera `fano_transport.npz`.
- `plot_fano.ipynb` lê os dados e gera os três painéis de transporte, densidade e fluxo.

Os resultados de 401 energias são validados por unitatividade da matriz $S$; os mapas locais usam funções de onda espalhadas das entradas esquerda e direita; a corrente é agregada nos enlaces da lattice e visualizada por setas normalizadas.

### Conclusão metodológica

O estudo confirma que o formalismo foi implementado de maneira reproduzível e rastreável. A transmissão recíproca, a unitividade, o Fano próximo de $0.25$, as densidades e os mapas de corrente constituem evidências complementares compatíveis com transporte complexo em uma cavidade deformada.

A classificação de caos quântico não pode ser sustentada isoladamente por um único indicador. Ela requer convergência, análise por simetrias, ensemble amplo e comparação entre observáveis clássicos, espectrais e abertos. Esses limites fazem parte da interpretação final e não invalidam a conclusão do projeto neste modelo calculado.
