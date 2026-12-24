# Análise Fatorial Confirmatória (CHYPS-V BR) e Replicação de Price et al. (2025)

Este relatório documenta duas investigações complementares sobre a versão em português brasileiro da **Cardiff Hypersensitivity Scale – Visual (CHYPS-V BR)** com os dados coletados na plataforma NeuroVision:

1. **Validação estrutural e psicométrica (AFC e fidedignidade):** verifica se a estrutura de **4 fatores + 1 fator geral (modelo bifactor)** proposta por Price, Sumner & Powell (2025a, *Vision Research* 233, 108610) se confirma nos dados brasileiros.
2. **Replicação transdiagnóstica (comparação entre condições clínicas e neurodivergência):** verifica se os perfis de hipersensibilidade visual nos quatro subtipos diferem entre condições neurológicas, psiquiátricas e de neurodesenvolvimento, replicando Price, Sumner & Powell (2025b, *Vision Research* 234, 108640).

> **Conformidade de privacidade (LGPD):** Os dados brutos de respondentes (`questionnaire_3_report.json`) e quaisquer CSVs com linhas individuais permanecem estritamente fora do repositório Git. Este relatório e os arquivos versionados contêm apenas código, metadados e estatísticas agregadas.

---

## Guia de Leitura: Siglas, Conceitos e Parâmetros

Para tornar os resultados acessíveis a leitores de diferentes áreas (ciência da computação, neurociência e psicometria), os principais termos e métricas utilizados ao longo deste relatório são resumidos abaixo.

### A. Instrumento, Filtragem e Grupos Clínicos

| Sigla / Termo | Significado e papel na análise |
|---|---|
| **CHYPS-V BR** | *Cardiff Hypersensitivity Scale – Visual* (versão PT-BR, tradução *Deepseek-v3.2-deepthink*). Questionário de 20 itens (`Q1`–`Q20`), pontuados de 0 (*Quase nunca*) a 3 (*Quase sempre*), total de 0 a 60 pontos. Mede desconforto físico visual (dor, cansaço ou tensão ocular/cefaleia). |
| **Subescalas (4 fatores)** | **Brilho** (*Brightness*: Q3, Q7, Q9, Q14, Q19), **Padrão** (*Pattern*: Q1, Q5, Q12, Q15, Q20), **Estroboscópico** (*Strobing*: Q2, Q6, Q10, Q16, Q18) e **IVE** (*Intense Visual Environments* — ambientes visualmente intensos, ex.: supermercados, multidões: Q4, Q8, Q11, Q13, Q17). Cada subescala vai de 0 a 15 pontos. |
| **TR1** | Pergunta inicial de checagem de compreensão (*"o que queremos dizer com 'desconfortável'"*). Exclui quem escolhe distratores emocionais (perturbador, assustador, repugnante) em vez da definição física correta. |
| **QS10** | Pergunta de autorrelato de diagnósticos prévios ou identificação com condições clínicas/neurodivergência (múltipla escolha, incluindo *Nenhum* e *Prefiro não responder*). |
| **HiTOP** | *Hierarchical Taxonomy of Psychopathology* (Kotov et al., 2017): modelo dimensional que agrupa condições psiquiátricas altamente correlacionadas em espectros para reduzir colinearidade na regressão. Seguindo Price et al. (2025b): **Distress** (Depressão, TAG, TEPT), **Fear** (Ansiedade Social, Pânico, TOC, Agorafobia) e **Patologia Alimentar** (*Eating Pathology*: Anorexia, Bulimia, TCAP). |

### B. Análise Fatorial Confirmatória (AFC) e Fidedignidade

| Sigla / Parâmetro | O que mede e como interpretar |
|---|---|
| **AFC** | *Análise Fatorial Confirmatória*: testa se uma estrutura teórica predefinida (quais itens pertencem a quais fatores) se ajusta às correlações observadas nos dados. |
| **KMO e Bartlett** | Testes prévios de adequação: **KMO** (*Kaiser-Meyer-Olkin*, 0 a 1; ≥ 0,80 é bom, ≥ 0,90 excelente) mede quanta variância é compartilhada entre itens; **Bartlett** testa se a matriz de correlações difere de uma matriz identidade ($p < 0,05$ desejado). |
| **Policórica / WLSMV** | Como os itens têm apenas 4 categorias ordinais (0–3), usam-se **correlações policóricas** (que estimam correlações entre variáveis latentes contínuas) com o estimador **WLSMV** (*Weighted Least Squares Mean and Variance adjusted*, equivalente ao DWLS com correções robustas no `lavaan`). |
| **Bifactor ortogonal** | Modelo de Price (2025a): cada item carrega simultaneamente em **1 fator geral ($g$)** (sensibilidade visual global) e em **1 fator específico** (Brilho, Padrão, Estroboscópico ou IVE), com fatores não correlacionados entre si. Resulta em $190 - 40 = \mathbf{150}$ graus de liberdade (`df`). |
| **4 fatores correlacionados** | Modelo alternativo sem fator geral: cada item carrega apenas em sua subescala (20 cargas) e as 4 subescalas correlacionam-se entre si (6 correlações), resultando em $190 - 26 = \mathbf{164}$ `df`. |
| **Solução própria vs. Heywood** | Uma solução é **própria** quando o otimizador converge sem avisos de gradiente e sem **casos de Heywood** (variâncias residuais negativas ou cargas padronizadas $> 1$, sinal de que o modelo pede mais informação do que a amostra suporta). |
| **Scaled vs. Robust** | No `lavaan` com `WLSMV`, **scaled** usa a correção tradicional de Satorra-Bentler/WLSMV nos índices; **robust** aplica uma correção mais conservadora (Brosseau-Liard & Savalei) que corrige melhor o erro amostral e é a métrica reportada por Price (2025a). Nunca se devem comparar índices *scaled* de um estudo com índices *robust* de outro. |
| **χ²/df** | Razão qui-quadrado sobre graus de liberdade. Como $\chi^2$ infla com $N$, valores de $\chi^2/df < 5$ (ideal $< 2\text{–}3$) indicam bom ajuste. |
| **CFI e TLI** | *Comparative Fit Index* e *Tucker-Lewis Index* (0 a 1): comparam o modelo proposto com um modelo nulo de independência. Referência (Hu & Bentler, 1999): **$> 0,95$** ótimo (0,90–0,95 aceitável/limítrofe). |
| **RMSEA** | *Root Mean Square Error of Approximation*: erro de aproximação por grau de liberdade (penaliza complexidade). Referência: **$< 0,06$** bom, $< 0,08$ aceitável; Price (2025a) obteve $0,09$ (limítrofe). |
| **SRMR e SRMR/R̄²** | *Standardized Root Mean Square Residual*: resíduo médio padronizado das correlações (**$< 0,08$** bom). **SRMR/R̄²** divide o SRMR pela média das comunalidades ($R^2$) dos itens; valores **$< 0,05$** indicam baixo erro relativo (Shi et al., 2018). |
| **λ, h², ECV, PUC, ω_h** | **$\lambda$** = carga fatorial padronizada (força da relação item–fator); **$h^2$** = comunalidade (proporção da variância do item explicada pelos fatores); **ECV** = proporção da variância comum explicada por $g$ (ECV $> 0,70$ indica forte unidimensionalidade essencial); **PUC** = proporção de correlações não contaminadas por fatores de grupo; **$\omega_h$** = fidedignidade atribuível exclusivamente ao fator geral $g$. |
| **α, α ordinal, ω** | **$\alpha$ de Cronbach** (consistência interna clássica com base em covariâncias de Pearson; $\ge 0,70$ razoável, $\ge 0,80$ boa, $\ge 0,90$ excelente); **$\alpha$ ordinal** (calculado na matriz policórica); **$\omega$ de McDonald** (baseado nas cargas da AFC, menos enviesado que $\alpha$ quando as cargas diferem). |

### C. Análises Transdiagnósticas e Regressões

| Sigla / Parâmetro | O que mede e como interpretar |
|---|---|
| **Escore $z$** | Diferença entre a média do grupo clínico e a média do grupo controle (`Nenhum` exclusivo), dividida pelo desvio-padrão do controle: $z = (\bar{x}_{\text{grupo}} - \bar{x}_{\text{controle}}) / \text{DP}_{\text{controle}}$. Ex.: $z = +1,0$ significa que o grupo está 1 desvio-padrão acima dos controles. |
| **d de Cohen e Welch-Holm** | **$d$ de Cohen** mede o tamanho de efeito padronizado entre dois grupos (0,2 pequeno; 0,5 médio; 0,8 grande). **Teste $t$ de Welch** compara médias sem assumir variâncias iguais, com correção de **Holm** para controlar falsos positivos em testes múltiplos. |
| **Coeficiente φ (*phi*)** | Correlação de Pearson entre duas variáveis binárias (0/1), medindo o grau de **comorbidade** (coocorrência) entre pares de diagnósticos. |
| **Regressão Múltipla ($B$, EP, HC3, VIF, $R^2$)** | Modela o escore bruto de cada subescala (0–15) em função de todos os diagnósticos e da idade simultaneamente (*forced entry*). **$B$** é o incremento médio na subescala atribuível **exclusivamente** àquela condição (controlando comorbidades e idade). **HC3** são erros-padrão robustos à heterocedasticidade (recomendados quando os resíduos violam normalidade no teste de **Shapiro-Wilk** ou homocedasticidade no teste de **Breusch-Pagan**). **VIF** (*Variance Inflation Factor*, ideal $< 5$) verifica ausência de multicolinearidade. **$R^2$** indica a proporção da variância explicada pelo modelo. |

---

## 1. Funil da Amostra e Perfil Sociodemográfico

A preparação dos dados seguiu rigorosamente critérios determinísticos para garantir qualidade sem introduzir viés pós-hoc: exigiu-se compreensão correta do conceito físico de desconforto (`TR1`), preenchimento completo dos 20 itens (`Q1`–`Q20`), data de nascimento válida na data da submissão e eliminação de envios duplicados (mantendo apenas a resposta mais recente).

| Etapa do funil (amostra primária) | Removidos | N restante |
|---|---:|---:|
| Submissões brutas no export | 0 | 531 |
| Exclusão por erro na checagem de compreensão (`TR1`) | 106 | 425 |
| Respostas completas nos 20 itens (`Q1`–`Q20`) | 0 | 425 |
| Data de nascimento válida na data de envio | 0 | 425 |
| Remoção de duplicatas (mantida a submissão mais recente) | 2 | **423** |

- **Amostra primária (`N = 423`):** a razão respondente/item atingiu **21.15:1**, mais do que dobrando a meta mínima de 10:1 ($N = 200$) adotada por Price et al. (2025a) e superando a faixa empírica de $N \ge 350\text{–}400$ necessária para estabilidade dos índices robustos no estimador WLSMV. A idade média foi de **28,86** anos (DP = 12,93, mediana = 24,41, intervalo observado de 9,1 a 71,2 anos), composta por **359** adultos ($\ge 18$ anos) e **64** menores ($< 18$ anos).
- **Sexo biológico ao nascer (`QS4`):** Feminino = 219 (51.8%), Masculino = 201 (47.5%), Prefiro não responder = 3.
- **Status diagnóstico (`QS10`, amostra primária):** Controles sem diagnóstico (`Nenhum` exclusivo) = **240**; declararam ao menos uma condição clínica/neurodivergência do escopo de Price = **168**; recusaram responder (`Prefiro não responder`) = **15** (resultando em **$N = 408$** com status diagnóstico completo para comparações clínicas e regressões).
- **Cenário de sensibilidade apenas adultos (`N = 359`):** idade média = 31,10 anos (DP = 12,78), com 193 controles e 154 participantes com condição declarada. Este recorte permite verificar se a inclusão de menores de 18 anos (não presentes na coorte adulta de Price) altera a estrutura fatorial ou as regressões.

---

## 2. Validação do Pipeline de AFC na Coorte 5 de Price (2025a)

Antes de aplicar o modelo estatístico aos dados brasileiros, é essencial comprovar que a implementação computacional no R reproduz exatamente o modelo do artigo original. Para isso, rodamos a mesma sintaxe no `lavaan` 0.7.4 (`ordered = TRUE`, `estimator = "WLSMV"`, `orthogonal = TRUE`, `std.lv = TRUE`) sobre o banco público da Coorte 5 de Price (`Price CHYPS Cohort 5.sav`, $n = 1817$):

| Referência / Amostra | n | Soluções próprias | df | CFI robust | TLI robust | RMSEA robust | SRMR | χ²/df (bruto / scaled) | SRMR/R̄² |
|---|---:|---|---:|---:|---:|---:|---:|---|---:|
| Price et al. (2025a) — metade confirmatória | 909 | — | 150 | 0,95 | 0,93 | 0,09 | 0,03 | 1,21 / — | 0,04 |
| Nossa validação — Coorte 5 inteira | 1817 | 1/1 | 150 | 0,960 | 0,949 | 0,074 | 0,026 | 1,83 / 3,56 | 0,035 |
| Benchmark Price Coorte 5 em $n = 423$ (30 sorteios, mediana) | 423 | 23/30 | 150 | 0,939 [0,82–0,98] | 0,922 | 0,097 | 0,035 | — | — |

**Leitura da validação:**
- **Especificação confirmada (`df = 150`):** O grau de liberdade exato ($150$) e a correlação altíssima entre as cargas estimadas e a Tabela S9 publicada por Price et al. (2025a) (**$r = 0,970$** para o fator geral $g$ e **$r = 0,961$** para os fatores específicos) comprovam que o pipeline replica fielmente a modelagem original.
- **Benchmark realista para $n = 423$:** Ao sortear 30 subamostras de exatos $n = 423$ participantes da própria Coorte 5 de Price, apenas **23/30 (76,7%)** produziram solução própria, com `CFI robust` mediano de **0,939** (variando de **0,817 a 0,979**) e `RMSEA robust` mediano de **0,097**. Isso mostra que, mesmo nos dados originais em inglês com $n = 423$, o estimador `WLSMV` produz `RMSEA robust` próximo a 0,10 e variação considerável no `CFI robust`.

---

## 3. Análise Fatorial Confirmatória (CHYPS-V BR)

### 3.1 Adequação da amostra e comparação de modelos

Testamos três hipóteses concorrentes para a estrutura latente dos 20 itens da CHYPS-V BR, além de cinco cenários de sensibilidade para avaliar o impacto das decisões de limpeza dos dados (inclusão de menores, remoção de duplicatas, remoção de respondentes com os 20 itens idênticos e não aplicação do filtro `TR1`):

- **Bifactor ortogonal (`df = 150`):** modelo principal de Price (2025a), onde um fator geral $g$ explica a variância compartilhada por todos os itens e quatro fatores específicos ortogonais explicam a variância residual de cada subescala.
- **4 fatores correlacionados (`df = 164`):** modelo clássico de subescalas sem fator geral explícito, onde os quatro fatores se correlacionam livremente.
- **1 fator unidimensional (`df = 170`):** modelo nulo substantivo, que assume que todos os 20 itens medem apenas um único construto indiferenciado.

```mermaid
flowchart TB
    G(("Fator Geral g\nHipersensibilidade Visual"))
    B["Brilho\nQ3, Q7, Q9, Q14, Q19"]
    P["Padrão\nQ1, Q5, Q12, Q15, Q20"]
    E["Estroboscópico\nQ2, Q6, Q10, Q16, Q18"]
    I["IVE\nQ4, Q8, Q11, Q13, Q17"]
    G -->|"20 cargas livres"| B
    G --> P
    G --> E
    G --> I
    FB(("Específico Brilho")) -->|"5 cargas"| B
    FP(("Específico Padrão")) -->|"5 cargas"| P
    FE(("Específico Estrobo.")) -->|"5 cargas"| E
    FI(("Específico IVE")) -->|"5 cargas"| I
    NOTE["Fatores ortogonais: 190 correlações − 40 cargas livres = 150 df"]
    classDef g fill:#eeeeee,stroke:#555555,color:#111111;
    classDef b fill:#fff3b0,stroke:#b8a000,color:#111111;
    classDef p fill:#c8e6c9,stroke:#2e7d32,color:#111111;
    classDef e fill:#f8bbd0,stroke:#ad1457,color:#111111;
    classDef i fill:#bbdefb,stroke:#1565c0,color:#111111;
    classDef n fill:#ffffff,stroke:#999999,stroke-dasharray:4 4,color:#333333;
    class G g;
    class B,FB b;
    class P,FP p;
    class E,FE e;
    class I,FI i;
    class NOTE n;
```

- **Adequação fatorial prévia (matriz policórica, $N = 423$):** KMO global = **0,919** (MSA individual entre 0,864 e 0,966 — todos acima de 0,86); teste de esfericidade de Bartlett $\chi^2(190) = 6443,0$, $p < 0,001$. Os dados são altamente adequados à modelagem fatorial.

| Cenário / Modelo | N | Solução própria | df | χ²/df (bruto / scaled) | CFI scaled | TLI scaled | RMSEA scaled | CFI robust | TLI robust | RMSEA robust [IC 90%] | SRMR | SRMR/R̄² |
|---|---:|---|---:|---|---:|---:|---:|---:|---:|---|---:|---:|
| Primária — Bifactor ortogonal | 423 | Sim | 150 | 1,44 / 2,22 | 0,977 | 0,971 | 0,054 | 0,904 | 0,878 | 0,098 [0,08–0,11] | 0,051 | 0,081 |
| Primária — 4 fatores correlacionados | 423 | Sim | 164 | 1,51 / 2,24 | 0,974 | 0,970 | 0,054 | 0,890 | 0,873 | 0,100 [0,09–0,11] | 0,053 | 0,088 |
| Primária — 1 fator (unidimensional) | 423 | Sim | 170 | 2,86 / 3,73 | 0,942 | 0,935 | 0,080 | 0,809 | 0,787 | 0,130 [0,12–0,14] | 0,072 | 0,136 |
| Adultos (≥ 18) — Bifactor ortogonal | 359 | Sim | 150 | 1,15 / 1,82 | 0,984 | 0,980 | 0,048 | 0,910 | 0,886 | 0,098 [0,08–0,11] | 0,049 | 0,076 |
| Adultos (≥ 18) — 4 fatores correlacionados | 359 | Sim | 164 | 1,26 / 1,90 | 0,981 | 0,978 | 0,050 | 0,899 | 0,883 | 0,099 [0,08–0,11] | 0,052 | 0,085 |
| Adultos (≥ 18) — 1 fator (unidimensional) | 359 | Sim | 170 | 2,50 / 3,22 | 0,951 | 0,946 | 0,079 | 0,816 | 0,794 | 0,131 [0,12–0,14] | 0,072 | 0,132 |
| Com duplicatas — Bifactor ortogonal | 425 | Sim | 150 | 1,45 / 2,27 | 0,976 | 0,970 | 0,055 | 0,902 | 0,876 | 0,100 [0,09–0,11] | 0,050 | 0,079 |
| Com duplicatas — 4 fatores correlacionados | 425 | Sim | 164 | 1,52 / 2,28 | 0,974 | 0,969 | 0,055 | 0,890 | 0,872 | 0,102 [0,09–0,11] | 0,052 | 0,086 |
| Sem idênticos-20 — Bifactor ortogonal | 405 | Não (Heywood) | 150 | 1,40 / NA | NA | NA | NA | NA | NA | NA | 0,052 | 0,086 |
| Sem idênticos-20 — 4 fatores correlacionados | 405 | Sim | 164 | 1,49 / 2,14 | 0,974 | 0,970 | 0,053 | 0,887 | 0,870 | 0,097 [0,08–0,11] | 0,055 | 0,095 |
| Sem filtro TR1 — Bifactor ortogonal | 527 | Não (Heywood) | 150 | 1,69 / 2,66 | 0,975 | 0,968 | 0,056 | 0,906 | 0,881 | 0,098 [0,09–0,11] | 0,049 | 0,079 |
| Sem filtro TR1 — 4 fatores correlacionados | 527 | Sim | 164 | 1,86 / 2,79 | 0,970 | 0,965 | 0,058 | 0,887 | 0,869 | 0,103 [0,09–0,11] | 0,052 | 0,086 |

**Como interpretar os resultados da tabela acima:**
1. **Convergência alcançada com o novo N (e importância do filtro `TR1`):** No piloto anterior com $N = 180$, o bifactor não produzia solução própria. Agora, com $N = 423$ (primária) e $N = 359$ (apenas adultos), o **bifactor ortogonal (`df = 150`) convergiu com solução própria (sem casos de Heywood e sem avisos)**. Por outro lado, manter os 106 participantes que erraram `TR1` ($N = 527$) gerou um caso de Heywood (`Q10` com variância residual negativa), e excluir os 18 participantes com resposta constante nos 20 itens ($N = 405$) gerou Heywood em `Q11`. Isso valida empiricamente tanto a necessidade do filtro de compreensão `TR1` quanto a decisão de não excluir respostas uniformes sem evidência de descuido.
2. **O modelo multidimensional supera claramente o modelo unidimensional ($N = 423$):** O modelo de 1 fator apresenta ajuste inadequado (`CFI robust = 0,809`, `RMSEA robust = 0,130`, `SRMR = 0,072`). Já o bifactor e os 4 fatores correlacionados melhoram drasticamente o ajuste, com vantagem do bifactor (`CFI robust = 0,904` vs. `0,890`; `SRMR = 0,051` vs. `0,053`). Nos índices *scaled*, ambos superam folgadamente os cortes de Hu & Bentler (`CFI = 0,977`, `TLI = 0,971`, `RMSEA = 0,054`). Nos índices *robust*, `RMSEA = 0,098` reproduz exatamente o benchmark da Coorte 5 em $n = 423$ (`0,097`), enquanto `CFI = 0,904` e `TLI = 0,878` ficam abaixo do ideal ($> 0,95$), refletindo em parte maior concentração de variância no fator geral na amostra brasileira.
3. **Significado dos índices bifactor (ECV, PUC e $\omega_h$):** Na amostra primária ($N = 423$), obtivemos **ECV = 0,798**, **PUC = 0,789**, **$\omega_h = 0,917$** e **$\omega_t = 0,966$**. Em termos psicométricos, isso indica que cerca de **80% da variância comum** dos itens deve-se ao fator geral de hipersensibilidade visual ($g$), e mais de 91% da variância do escore total reflete esse fator geral (Price encontrou $\text{ECV} = 0,64\text{–}0,71$). Na prática, isso justifica plenamente o uso do **escore total da CHYPS-V BR** como medida robusta de hipersensibilidade visual geral, ao mesmo tempo em que mostra que os fatores específicos de **Brilho** e **Padrão** acrescentam informação distinta acima de $g$.

![Cargas padronizadas do Bifactor](figures/fig01_cfa_loadings_comparison.png)

### 3.2 Cargas fatoriais e diagnósticos de itens (N = 423)

A tabela abaixo detalha o comportamento individual de cada um dos 20 itens: média e desvio-padrão na escala de 0–3, percentual de respostas no piso zero (`% Chão`), correlação do item com os demais 4 itens de sua subescala (`r item-resto`, esperado $> 0,30$), consistência interna da subescala caso o item fosse removido (`α sem item`), e as cargas padronizadas obtidas na AFC bifactor ($\lambda_g$ e $\lambda_{\text{esp}}$), na AFC de 4 fatores correlacionados ($\lambda$) e na Tabela S9 de Price et al. (2025a).

| Item | Subescala | Média (DP) | % Chão (0) | r item-resto | α sem item | Bifactor λ_g | Bifactor λ_esp (p) | 4-Fatores λ | Price S9 (g / esp) |
|---|---|---:|---:|---:|---:|---:|---|---:|---|
| Q1 | Padrão | 0,50 (0,82) | 66,0% | 0,71 | 0,769 | 0,708 | 0,491 (< 0,001) | 0,831 | 0,76 / 0,40 |
| Q2 | Estroboscópico | 0,46 (0,82) | 70,9% | 0,60 | 0,823 | 0,731 | 0,398 (0,071) | 0,806 | 0,80 / 0,25 |
| Q3 | Brilho | 1,28 (1,04) | 28,1% | 0,58 | 0,798 | 0,658 | 0,232 (< 0,001) | 0,742 | 0,74 / 0,27 |
| Q4 | IVE | 0,26 (0,62) | 82,0% | 0,51 | 0,707 | 0,779 | 0,061 (0,731) | 0,782 | 0,83 / 0,24 |
| Q5 | Padrão | 0,90 (0,99) | 43,7% | 0,55 | 0,829 | 0,657 | 0,263 (< 0,001) | 0,740 | 0,73 / 0,37 |
| Q6 | Estroboscópico | 0,94 (1,02) | 43,5% | 0,67 | 0,803 | 0,749 | 0,190 (0,741) | 0,790 | 0,69 / 0,61 |
| Q7 | Brilho | 1,33 (1,08) | 29,1% | 0,62 | 0,786 | 0,582 | 0,519 (< 0,001) | 0,707 | 0,61 / 0,47 |
| Q8 | IVE | 0,87 (1,00) | 47,0% | 0,54 | 0,691 | 0,805 | -0,055 (0,755) | 0,804 | 0,88 / 0,01 |
| Q9 | Brilho | 1,54 (1,07) | 20,1% | 0,64 | 0,781 | 0,669 | 0,365 (< 0,001) | 0,772 | 0,71 / 0,35 |
| Q10 | Estroboscópico | 0,74 (0,99) | 56,0% | 0,63 | 0,813 | 0,690 | 0,557 (0,354) | 0,770 | 0,82 / 0,21 |
| Q11 | IVE | 0,79 (1,00) | 53,2% | 0,47 | 0,722 | 0,524 | 0,404 (0,271) | 0,542 | 0,77 / 0,31 |
| Q12 | Padrão | 0,26 (0,60) | 80,8% | 0,60 | 0,808 | 0,747 | 0,326 (< 0,001) | 0,842 | 0,85 / 0,39 |
| Q13 | IVE | 0,49 (0,83) | 68,3% | 0,56 | 0,679 | 0,691 | 0,362 (0,141) | 0,705 | 0,85 / 0,42 |
| Q14 | Brilho | 1,13 (1,07) | 35,5% | 0,60 | 0,792 | 0,585 | 0,454 (< 0,001) | 0,700 | 0,68 / 0,43 |
| Q15 | Padrão | 0,37 (0,72) | 73,8% | 0,68 | 0,781 | 0,769 | 0,412 (< 0,001) | 0,884 | 0,84 / 0,42 |
| Q16 | Estroboscópico | 1,33 (1,06) | 26,2% | 0,72 | 0,788 | 0,805 | 0,196 (0,720) | 0,848 | 0,81 / 0,30 |
| Q17 | IVE | 0,30 (0,72) | 81,8% | 0,53 | 0,695 | 0,751 | 0,199 (0,114) | 0,760 | 0,83 / 0,27 |
| Q18 | Estroboscópico | 0,84 (1,04) | 51,5% | 0,62 | 0,818 | 0,792 | 0,006 (0,990) | 0,813 | 0,70 / 0,47 |
| Q19 | Brilho | 1,05 (1,08) | 40,7% | 0,64 | 0,781 | 0,697 | 0,342 (< 0,001) | 0,799 | 0,71 / 0,34 |
| Q20 | Padrão | 0,37 (0,78) | 77,1% | 0,66 | 0,786 | 0,685 | 0,536 (< 0,001) | 0,820 | 0,78 / 0,50 |

**Correlações entre fatores no modelo de 4 fatores correlacionados ($N = 423$):** Brilho–Padrão = 0,721, Brilho–Estroboscópico = 0,822, Brilho–IVE = 0,853, Padrão–Estroboscópico = 0,793, Padrão–IVE = 0,908, Estroboscópico–IVE = 0,899.

**Diagnóstico dos itens:**
- **Fator geral ($g$):** Todos os 20 itens superaram o limiar de $0,45$ adotado por Price ($0,524$ a $0,805$, $p < 0,001$), confirmando excelente convergência sobre o construto global.
- **Fatores específicos:** Todos os 5 itens de **Brilho** ($\lambda_{\text{esp}} = 0,232\text{–}0,519$, $p < 0,001$) e todos os 5 itens de **Padrão** ($\lambda_{\text{esp}} = 0,263\text{–}0,536$, $p < 0,001$) mantiveram cargas específicas estatisticamente significativas. Já em **Estroboscópico** e **IVE**, após extrair $g$, as cargas específicas apresentaram erros-padrão elevados e não atingiram significância — comportamento explicado diretamente pelas altíssimas correlações latentes entre Padrão–IVE ($0,908$) e Estroboscópico–IVE ($0,899$) no modelo de 4 fatores.
- **Atenção especial ao item `Q11` (*lugares desorganizados*) e `Q8` (*cores brilhantes → dor de cabeça*):** O `Q11` teve a menor carga no modelo de 4 fatores ($0,542$) e menor correlação item–resto ($0,47$), ainda assim acima do mínimo aceitável ($> 0,30$). Já o `Q8` repetiu exatamente o padrão observado na Tabela S9 de Price: carga altíssima em $g$ ($0,805$; Price: $0,88$) e carga específica praticamente nula no IVE ($-0,055$; Price: $0,01$), mostrando que dor de cabeça com cores brilhantes reflete mais sensibilidade visual geral do que especificidade de ambientes complexos.

### 3.3 Estatísticas descritivas e fidedignidade (N = 423)

Abaixo comparamos a distribuição dos escores (0–60 no total; 0–15 por subescala) e os coeficientes de fidedignidade (consistência interna) no CHYPS-V BR frente aos valores publicados por Price et al. (2025a, $n = 2591$). A coluna `Média/item` divide a média da subescala por 5 (ou por 20 no total) para colocar todas as escalas na mesma régua de 0 a 3.

| Escala | Itens | Média (DP) | Mediana [Q1–Q3] | % Escore 0 | Média/item | α [IC 95% bootstrap] | α ordinal | ω (AFC) | Price α / ω |
|---|---:|---:|---|---:|---:|---|---:|---:|---|
| Total | 20 | 15,73 (11,98) | 12,0 [7,0–23,0] | 3,8% | 0,79 | 0,925 [0,912–0,936] | 0,954 | 0,966 | 0,94 / 0,94 |
| Brilho | 5 | 6,33 (4,08) | 6,0 [3,0–9,0] | 5,2% | 1,27 | 0,822 [0,792–0,848] | 0,858 | 0,862 | 0,89 / 0,84* |
| Padrão | 5 | 2,40 (3,06) | 1,0 [0,0–3,0] | 32,4% | 0,48 | 0,829 [0,786–0,862] | 0,907 | 0,914 | 0,84 / 0,90* |
| Estroboscópico | 5 | 4,30 (3,88) | 3,0 [1,0–7,0] | 17,3% | 0,86 | 0,842 [0,810–0,867] | 0,893 | 0,902 | 0,88 / 0,88 |
| IVE | 5 | 2,70 (2,98) | 2,0 [0,0–4,0] | 27,7% | 0,54 | 0,744 [0,685–0,790] | 0,844 | 0,845 | 0,85 / 0,86 |

*Nota: Nos artigos originais de Price, a Tabela 4 de 2025a e a Seção 2.2.2 de 2025b invertem os valores de α entre Brilho e Padrão (0,84 e 0,89).* No CHYPS-V BR, observa-se a mesma hierarquia de endosso descrita por Price: **Brilho** é o fator mais endossado (`média/item = 1,27`), seguido por **Estroboscópico** (`0,86`), enquanto **IVE** (`0,54`) e **Padrão** (`0,48`) concentram mais respostas zero (efeito-chão de 27,7% e 32,4%). Em fidedignidade, o escore total atinge nível excelente ($\alpha = 0,925$, $\alpha_{\text{ordinal}} = 0,954$, $\omega = 0,966$) e todas as subescalas atingem $\omega \ge 0,845$ e $\alpha_{\text{ordinal}} \ge 0,844$; apenas o $\alpha$ clássico de IVE (`0,744`) fica em faixa razoável, reflexo da forte assimetria ordinal e da carga mais baixa de `Q11`.

---

## 4. Replicação de Price et al. (2025b) — Subtipos Transdiagnósticos

Seguindo a metodologia de Price et al. (2025b, *Vision Research* 234, 108640), a investigação transdiagnóstica ocorre em **dois estágios complementares**:
1. **Estágio 1 (escores $z$ brutos):** mede a *experiência clínica real* de pessoas com cada diagnóstico em comparação a controles sem diagnósticos, mantendo as comorbidades naturais.
2. **Estágio 2 (regressões múltiplas):** controla estatisticamente a coocorrência entre condições (e a idade) para isolar o quanto cada rótulo diagnóstico **contribui de forma única** para cada subtipo de hipersensibilidade visual.

### 4.1 Grupos clínicos/neurodivergência e escores z contra controles (Price Fig. 1)

Os escores brutos de cada grupo foram padronizados em escores $z$ contra o grupo de referência sem diagnósticos (`Nenhum` exclusivo, $n = 240$; média total = 12,23, DP = 9,87). Um valor de $z = 0$ equivale exatamente à média dos controles; valores positivos indicam quantos desvios-padrão o grupo se situa acima dos controles.

Adotando o limiar de poder estatístico de Price ($n > 23$ para $\alpha = 0,01$, poder = $0,80$ e tamanho de efeito pequeno):
- **Grupos com poder amostral ($n \ge 23$):** Distress ($n = 107$), TDAH ($n = 48$), Fear ($n = 47$), Migrânea ($n = 35$) e TEA ($n = 23$).
- **Grupos exploratórios ($n < 23$, descritivos apenas):** Patologia Alimentar ($n = 6$), Dislexia ($n = 5$), Fibromialgia ($n = 5$), Sinestesia ($n = 3$), PPPD ($n = 1$) e Dispraxia ($n = 0$).

| Grupo | n | Brilho z [IC 95%] | Padrão z [IC 95%] | Estrobo z [IC 95%] | IVE z [IC 95%] | Total z (d de Cohen) | p máximo (Welch Holm, 4 subescalas) |
|---|---:|---|---|---|---|---|---|
| Distress (HiTOP) | 107 | 0,72 [0,50, 0,94] | 0,65 [0,34, 0,96] | 0,63 [0,39, 0,87] | 0,84 [0,55, 1,13] | 0,85 (0,75) | < 0,001 |
| TDAH (ADHD) | 48 | 0,90 [0,60, 1,20] | 0,76 [0,34, 1,18] | 0,57 [0,25, 0,88] | 0,98 [0,55, 1,41] | 0,95 (0,92) | 0,002 |
| Fear (HiTOP) | 47 | 1,10 [0,75, 1,44] | 1,24 [0,71, 1,77] | 1,01 [0,62, 1,40] | 1,32 [0,84, 1,81] | 1,38 (1,26) | < 0,001 |
| Migrânea | 35 | 1,26 [0,93, 1,60] | 1,16 [0,62, 1,69] | 1,01 [0,65, 1,37] | 1,02 [0,61, 1,42] | 1,35 (1,33) | < 0,001 |
| TEA (Autism) | 23 | 1,43 [1,00, 1,85] | 1,72 [0,86, 2,58] | 1,26 [0,72, 1,79] | 1,34 [0,70, 1,98] | 1,71 (1,66) | 0,001 |
| Patologia Alimentar (HiTOP)* | 6 | 0,55 [-0,49, 1,58] | 0,47 [-0,48, 1,42] | 0,83 [-0,03, 1,69] | 0,81 [0,05, 1,58] | 0,80 (0,81) | Exploratório (n < 23) |
| Dislexia* | 5 | 1,52 [0,48, 2,57] | 1,39 [-0,62, 3,39] | 0,45 [-0,84, 1,73] | 0,54 [-0,71, 1,80] | 1,19 (1,19) | Exploratório (n < 23) |
| Fibromialgia* | 5 | 1,47 [0,57, 2,37] | 1,73 [-1,82, 5,27] | 1,54 [-0,65, 3,72] | 0,80 [-1,38, 2,98] | 1,70 (1,68) | Exploratório (n < 23) |
| Sinestesia* | 3 | 0,59 [-2,57, 3,75] | 1,10 [-5,07, 7,28] | 1,40 [-3,23, 6,04] | 1,59 [-2,40, 5,57] | 1,36 (1,34) | Exploratório (n < 23) |
| PPPD* | 1 | 1,58 | 3,93 | 3,31 | 3,42 | 3,52 | Exploratório (n < 23) |

**Leitura dos perfis transdiagnósticos (Fig. 2 e Fig. 3):**
- **Elevação universal nos quatro fatores:** Todos os 5 grupos com poder estatístico apresentaram escores significativamente superiores aos controles nas **quatro subescalas** simultaneamente ($p_{\text{Holm}} \le 0,002$, tamanhos de efeito de médios a muito grandes: $d = 0,75$ a $1,66$ no escore total). Esse resultado replica diretamente a tese central de Price et al. (2025b): a hipersensibilidade visual em todas as suas dimensões é um fenômeno **transdiagnóstico**, presente tanto em neurodivergências (TEA, TDAH) quanto em neurologia (migrânea) e saúde mental (Distress, Fear).
- **Padrões relativos por subescala:** Assim como em Price Fig. 1, o **TDAH** exibe predomínio relativo em **IVE** ($z = +0,98$) e **Brilho** ($+0,90$), enquanto **Distress** e **Fear** apresentam perfis mais isométricos (equilibrados entre os quatro fatores, com discreta elevação em IVE). No **TEA**, os quatro fatores são os mais elevados entre os grupos com poder ($z = +1,26$ a $+1,72$), com destaque para Padrão e Brilho (em Price, IVE era ligeiramente maior). Na **Migrânea**, Brilho ($+1,26$) e Padrão ($+1,16$) sobressaem discretamente.
- **Comorbidade (matriz $\phi$):** Como esperado na literatura e nos dados de Price (Fig. 2), há coocorrência moderada entre os grupos — especialmente **Distress–Fear** ($\phi = 0,33$), **TEA–Distress** ($\phi = 0,22$), **Distress–Migrânea** ($\phi = 0,20$) e **TEA–Fear** ($\phi = 0,18$) —, o que motiva as regressões do Estágio 2 para separar efeitos próprios de efeitos compartilhados.

![Escores z por grupo clínico](figures/fig02_zscores_radar.png)

![Matriz de comorbidade phi](figures/fig03_comorbidity_phi.png)

### 4.2 Regressões múltiplas controlando por comorbidade e idade (Price Tabela 1)

Foram ajustadas 4 regressões lineares múltiplas (*forced entry*, $N = 408$) prevendo o escore bruto (0–15) de cada subescala a partir dos 5 grupos com $n \ge 23$ e da idade exata. Cada coeficiente **$B$** representa o ganho esperado em pontos daquela subescala quando o participante relata aquela condição, mantendo todas as outras condições e a idade constantes.

Verificação de pressupostos: a multicolinearidade foi baixa em todos os modelos (máximo VIF = **1,187**, muito abaixo do limiar de 5). Como os resíduos apresentaram desvio de normalidade (Shapiro-Wilk $p < 0,001$) e heterocedasticidade (Breusch-Pagan $p \le 0,008$) devido ao efeito-chão das escalas, reportamos lado a lado os erros-padrão clássicos (**EP**) e os erros-padrão robustos (**EP HC3**).

| Subescala | F(6, 401) | R² | R² ajust. | p global |
|---|---:|---:|---:|---|
| Brilho (Brightness) | 15,64 | 0,190 | 0,177 | < 0,001 |
| Padrão (Pattern) | 12,87 | 0,162 | 0,149 | < 0,001 |
| Estroboscópico (Strobing) | 11,16 | 0,143 | 0,130 | < 0,001 |
| IVE (IVE) | 12,78 | 0,161 | 0,148 | < 0,001 |

| Preditor | Brilho B [EP / EP HC3] (p / p HC3) | Padrão B [EP / EP HC3] (p / p HC3) | Estrobo B [EP / EP HC3] (p / p HC3) | IVE B [EP / EP HC3] (p / p HC3) |
|---|---|---|---|---|
| TDAH (n=48) | 1,89*† [0,58 / 0,57] (0,001 / < 0,001) | 0,81 [0,44 / 0,52] (0,064 / 0,123) | 0,80 [0,56 / 0,57] (0,158 / 0,167) | 1,34*† [0,43 / 0,52] (0,002 / 0,010) |
| TEA (n=23) | 2,91*† [0,83 / 0,82] (< 0,001 / < 0,001) | 2,75*† [0,62 / 1,01] (< 0,001 / 0,007) | 2,60*† [0,80 / 0,95] (0,001 / 0,007) | 1,38* [0,61 / 0,72] (0,023 / 0,057) |
| Distress (n=107) | 0,82 [0,46 / 0,47] (0,071 / 0,077) | 0,20 [0,34 / 0,37] (0,566 / 0,590) | 0,72 [0,44 / 0,47] (0,106 / 0,127) | 0,88*† [0,33 / 0,37] (0,009 / 0,019) |
| Fear (n=47) | 2,00*† [0,62 / 0,68] (0,001 / 0,004) | 1,84*† [0,46 / 0,69] (< 0,001 / 0,008) | 2,02*† [0,60 / 0,76] (< 0,001 / 0,008) | 1,84*† [0,45 / 0,60] (< 0,001 / 0,002) |
| Migrânea (n=35) | 3,23*† [0,68 / 0,66] (< 0,001 / < 0,001) | 1,75*† [0,51 / 0,62] (< 0,001 / 0,005) | 2,15*† [0,66 / 0,65] (0,001 / 0,001) | 1,21*† [0,50 / 0,43] (0,015 / 0,005) |
| Idade (anos) | -0,02 [0,01 / 0,02] (0,281 / 0,362) | 0,00 [0,01 / 0,01] (0,896 / 0,910) | 0,02 [0,01 / 0,02] (0,106 / 0,187) | -0,01 [0,01 / 0,01] (0,430 / 0,499) |

*Nota: `*` indica $p < 0,05$ (OLS padrão); `†` indica $p < 0,05$ (HC3 robusto). Os losangos na Figura 4 mostram os coeficientes publicados por Price et al. (2025b, Tabela 1) como referência visual.*

**Como interpretar as regressões (e o dilema comorbidade vs. experiência clínica):**
- **Explicação de variância equivalente à original:** Os quatro modelos foram altamente significativos ($p < 10^{-10}$) e explicaram de **14,3% a 19,0%** da variância ($R^2$), praticamente idêntico aos **15% a 19%** relatados por Price et al. (2025b).
- **Preditores únicos mais consistentes:** **Migrânea** ($B = 1,21\text{–}3,23$), **Fear** ($B = 1,84\text{–}2,02$) e **TEA** ($B = 1,38\text{–}2,91$; $p = 0,023$ / HC3 $0,057$ em IVE) mantiveram contribuições únicas robustas em praticamente todos os fatores, em consonância com a literatura que aponta TEA e migrânea entre os preditores mais fortes da Tabela 1 de Price.
- **O caso de TDAH e Distress:** No Estágio 1 (escores $z$), tanto TDAH quanto Distress tinham elevação clara nos 4 fatores; após controlar pelas demais condições na regressão, **TDAH** manteve predição única significativa apenas em **IVE** ($B = +1,34, p = 0,002$) e **Brilho** ($B = +1,89, p = 0,001$), e **Distress** manteve predição única significativa apenas em **IVE** ($B = +0,88, p = 0,009$). Como discutem Price et al. (2025b, §4.2 e §5), isso **não significa** que pessoas com TDAH ou depressão/TAG não sintam desconforto com padrões ou luzes piscantes — significa que, estatisticamente, parte dessa variância é compartilhada com comorbidades frequentes como Fear e TEA. Por isso, escores $z$ e regressões devem ser sempre lidos em conjunto.

![Coeficientes de regressão vs. Price Table 1](figures/fig04_regression_coefficients.png)

### 4.3 Análises de sensibilidade (apenas adultos, todos os grupos observados e controle por sexo)

Para verificar se os achados da regressão dependem de escolhas analíticas ou variáveis de confusão, rodamos três especificações adicionais:

1. **Apenas adultos ($N = 347$ com status diagnóstico, 193 controles):** O padrão transdiagnóstico mantém-se idêntico: todos os 5 grupos principais permanecem significativamente elevados em todas as 4 subescalas, e os modelos de regressão explicam $R^2 = 0,153$–$0,197$ ($p < 10^{-9}$).
2. **Inclusão de grupos exploratórios ($n \ge 3$, 10 preditores, $N = 408$):** $R^2 = 0,149$–$0,196$, mantendo os coeficientes dos 5 grupos principais estáveis (VIF máximo = 1,220).
3. **Controle adicional por sexo biológico ($N = 405$):** O sexo feminino associou-se fortemente a maiores escores nas 4 subescalas (Brilho $B = +1,98$, Padrão $+1,60$, Estroboscópico $+2,66$, IVE $+1,75$, todos $p < 10^{-6}$), elevando o $R^2$ para **0,227–0,255**. Sob controle por sexo, **TDAH** (Brilho $B = 2,07$, IVE $B = 1,49$, $p \le 0,0003$), **TEA** ($B = 1,51$–$3,06$, $p < 0,01$) e **Fear** ($B = 1,61$–$1,75$, $p < 0,004$) mantiveram predição única significativa; já em **Migrânea** (condição mais prevalente em mulheres), o coeficiente para IVE atenuou-se ($B = 1,21 \to 0,64, p = 0,186$).

---

## 5. Síntese Comparativa: O que Replicou e Onde Há Divergências

| Aspecto | Price et al. (2025a / 2025b) | Nossa replicação (CHYPS-V BR, N = 423) | Concordância |
|---|---|---|---|
| Convergência da AFC bifactor (`df = 150`) | Solução própria ($n = 909$ / $1817$) | Solução própria em $N = 423$ e $N = 359$ | **Sim** |
| Ajuste da AFC bifactor | CFI robust 0,95; TLI 0,93; RMSEA 0,09; SRMR 0,03 | Scaled CFI 0,977, RMSEA 0,054; Robust CFI 0,904, RMSEA 0,098, SRMR 0,051 | **Parcial** (RMSEA/SRMR próximos; CFI robust menor) |
| Força do fator geral vs. específicos | ECV 0,64–0,71; todos os 4 específicos > 0,30 (exceto Q8) | ECV 0,80, $\omega_h = 0,92$; Brilho e Padrão sólidos; Estrobo/IVE colapsam em $g$ | **Parcial** (g mais dominante no BR) |
| Consistência interna (α / ω) | Total 0,94; subescalas 0,84–0,90 | Total 0,925 / 0,966; subescalas ω = 0,845–0,914 (IVE α = 0,744) | **Sim** (IVE α menor por Q11) |
| Elevação transdiagnóstica (escores z) | Todos os 4 fatores elevados em todos os grupos | Todos os 4 fatores elevados em todos os 5 grupos ($p_{\text{Holm}} \le 0,002$) | **Sim (replicado)** |
| Padrão por condição (Fig. 1) | IVE dominante em TDAH, TEA, Dislexia; isométrico em Distress/Fear | IVE dominante em TDAH; isométrico c/ leve IVE em Distress/Fear; Padrão/Brilho altos em TEA/Migrânea | **Parcial** |
| Regressões múltiplas (Tabela 1) | $R^2 = 0,15$–$0,19$; TEA e Migrânea em todos os fatores; TDAH só IVE | $R^2 = 0,14$–$0,19$; Fear, Migrânea e TEA fortes; TDAH em IVE e Brilho; Distress em IVE | **Substancial** |
| Grupos ausentes / subamostrados | 11 grupos com $n \ge 24$ (incl. PPPD $n=93$, Fibromialgia $n=96$) | 5 grupos com $n \ge 23$; Dislexia (5), Fibromialgia (5), Sinestesia (3), PPPD (1), Dispraxia (0) | **Limitação de amostra** |

---

## 6. Limitações e Reprodutibilidade

1. **Composição e tamanho dos grupos clínicos:** Cinco dos onze grupos de Price et al. (2025b) ainda têm $n < 23$ nesta coleta (Dislexia, Fibromialgia, Patologia Alimentar, Sinestesia, PPPD, Dispraxia), impossibilitando testar sua contribuição única na regressão sem risco de baixo poder estatístico.
2. **Perfil etário e inclusão de menores:** Nossa amostra é substancialmente mais jovem (mediana 24,4 anos vs. média 58,1 anos em Price) e inclui 64 participantes $< 18$ anos; contudo, a análise de sensibilidade apenas em adultos ($N = 359$) reproduziu integralmente tanto a AFC quanto os resultados transdiagnósticos.
3. **Pergunta de compreensão (`TR1`) e ausência de item de atenção:** Nossa plataforma oferece 1 tentativa em `TR1` (vs. 2 tentativas em Price) e não possui item de atenção separado (*"marque Strongly Agree"*).
4. **Assimetria e heteroscedasticidade nas regressões:** Os escores das subescalas têm efeito-chão (especialmente Padrão e IVE); os resultados críticos permanecem consistentes sob erros-padrão robustos HC3 (exceto `Autism` em IVE, $p = 0,023 \to 0,057$, e `Migraine` em IVE quando controlado por sexo).
5. **Diagnósticos autorrelatados:** Assim como em Price et al. (2025b), as condições em `QS10` baseiam-se em autorrelato/autoidentificação, sem confirmação clínica em prontuário.

### Reprodução local com `uv` (entrada privada fora do Git)

O projeto gerencia dependências Python via [`uv`](https://docs.astral.sh/uv/) (`cardiff-translation/pyproject.toml` e `uv.lock`). A partir da pasta `cardiff-translation/` (com R e `lavaan` disponíveis):

```bash
cd cardiff-translation
uv sync

uv run python scripts/prepare_chyps_replication.py \
  --input /caminho/privado/fora-do-git/questionnaire_3_report.json \
  --workdir /caminho/privado/fora-do-git/chyps_work \
  --summary-out results/chyps-cfa-replication/prep_summary.json

Rscript scripts/run_chyps_cfa.R \
  /caminho/privado/fora-do-git/chyps_work \
  "docs/osfstorage-archive/Price CHYPS Cohort 5.sav" \
  results/chyps-cfa-replication

Rscript scripts/run_price_transdiagnostic.R \
  /caminho/privado/fora-do-git/chyps_work \
  results/chyps-cfa-replication

uv run python scripts/build_chyps_replication_report.py \
  --out-dir results/chyps-cfa-replication
```

### Referências
- Kotov, R., et al. (2017). The Hierarchical Taxonomy of Psychopathology (HiTOP): A dimensional alternative to traditional nosologies. *Journal of Abnormal Psychology*, 126(4), 454–477. https://doi.org/10.1037/abn0000258
- Price, A., Sumner, P., & Powell, G. (2025a). Understanding the subtypes of visual hypersensitivity: Four coherent factors and their measurement with the Cardiff Hypersensitivity Scale (CHYPS). *Vision Research*, 233, 108610. https://doi.org/10.1016/j.visres.2025.108610
- Price, A., Sumner, P., & Powell, G. (2025b). The subtypes of visual hypersensitivity are transdiagnostic across neurodivergence, neurology and mental health. *Vision Research*, 234, 108640. https://doi.org/10.1016/j.visres.2025.108640
- Shi, D., Maydeu-Olivares, A., & DiStefano, C. (2018). The relationship between the standardized root mean square residual and model misspecification in factor analysis models. *Multivariate Behavioral Research*, 53(5), 676–694. https://doi.org/10.1080/00273171.2018.1476221
