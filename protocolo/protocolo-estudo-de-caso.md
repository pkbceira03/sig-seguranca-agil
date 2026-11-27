# Protocolo de Estudo de Caso

## Sumário

1. [Contexto](#1-contexto)
2. [Questões de Pesquisa](#2-questões-de-pesquisa)
3. [Proposições](#3-proposições)
4. [Design](#4-design)
5. [Seleção](#5-seleção)
6. [Procedimentos e Papéis](#6-procedimentos-e-papéis)
7. [Instrumentação e Coleta de Dados](#7-instrumentação-e-coleta-de-dados)
8. [Detalhamento das Métricas](#8-detalhamento-das-métricas)
9. [Análise](#9-análise)
10. [Validade do Plano](#10-validade-do-plano)
11. [Limitações do Estudo](#11-limitações-do-estudo)
12. [Relato](#12-relato)
13. [Cronograma](#13-cronograma)
14. [Referências](#referências)

---

## 1. Contexto

### 1.1 Objetivo

Analisar o impacto da integração de requisitos de segurança ao longo do ciclo de vida ágil, avaliando se as adaptações nas cerimônias das metodologias ágeis terão um resultado positivo tanto para o desenvolvimento quanto para a construção de um produto seguro.

### 1.2 Teoria

A teoria que fundamenta este estudo aponta que a integração de novas cerimônias específicas para a elicitação de requisitos de segurança nas metodologias ágeis do Lean Inception e do Scrum funciona como uma base para a construção de um produto de software seguro. O embasamento para isso é que a adição do SIG (*Softgoal Interdependency Graph*) de segurança facilita a elicitação e a revisão por dois motivos principais:

- O modelo já estará previamente construído, servindo como uma ferramenta de apoio, assim cada operacionalização do SIG entra no fluxo de trabalho como critério de aceitação dentro de *cards* funcionais do ZenHub, com a *label* `security`, garantindo rastreabilidade desde a concepção até a verificação automatizada.
- O conceito de *satisficing*, que garante que os objetivos de segurança sejam atingidos de forma satisfatória ou aceitável, sem a exigência de um cumprimento absoluto que travaria o andamento das *Sprints*.

Dessa forma, espera-se que seja possível desenvolver um software seguro sem alterar significativamente o esforço ou o tempo da equipe durante o processo de desenvolvimento.

## 2. Questões de Pesquisa

1. **Questão de Pesquisa 1:** Quais são os efeitos que o SIG trouxe para o produto final ao ser acompanhado desde a ideação até a fase de testes?
   - Métricas vinculadas: M1 (*Security Rating*), M2 (Cobertura de Código), M3 (Proporção de Dependências Vulneráveis), M4 (Segredos Expostos), M5 (Alertas DAST), M6 (Alertas CodeQL), M7 (Pontos de Risco no Ambiente), M8 (*Quality Gate Pass Rate*).

2. **Questão de Pesquisa 2:** Como a integração do SIG às cerimônias ágeis afetou o fluxo de trabalho da equipe em termos de esforço, tempo de desenvolvimento e bloqueios no *pipeline*?
   - Métricas vinculadas: M9 (Proporção de *Cards* com AC de Segurança), M10 (Densidade de ACs de Segurança), M11 (Diferença de *Cycle Time*), M12 (Taxa de Bloqueio de PRs).

## 3. Proposições

**P1 (vinculada a QP-1):** O produto orientado pelo SIG apresentará: *Security Rating* A em todos os repositórios ao final (M1); cobertura de código ≥ 80% no código novo (M2); proporção de dependências vulneráveis tendendo a 0% (M3); zero segredos expostos (M4 = 0); zero alertas DAST de severidade alta e média (M5: n_High = 0); zero alertas CodeQL (M6); Pontos de Risco no Ambiente com curva descendente (M7); e *Quality Gate Pass Rate* com tendência crescente (M8).

**P2 (vinculada a QP-2):** A proporção de *cards* com AC de segurança (M9) será crescente ao longo das *releases*, indicando integração gradual do SIG. A densidade de ACs de segurança (M10) será estável, indicando que o peso da segurança não cresce descontroladamente. O *overhead* de *Cycle Time* (M11) será baixo e estável, indicando integração sem atrito. A taxa de bloqueio de PRs de *cards* com a *label* `security` (M12_sec) será menor ou igual à de *cards* sem *label* (M12_sem), sinalizando que os ACs do SIG preveniram problemas.

## 4. Design

O *design* da pesquisa é estruturado como um estudo de caso único incorporado, com uma equipe de desenvolvimento que está dando continuidade a um projeto de software real no contexto da disciplina de Engenharia de Produto de Software (EPS). A escolha por essa equipe justifica-se pela abertura da disciplina para a realização da pesquisa, por ser um projeto realizado para um cliente real e pelo pesquisador ter feito parte do desenvolvimento da primeira equipe desse projeto. O caso estudado é o projeto, e as unidades de análise incorporadas são as *releases*, os *Pull Requests* e os repositórios.

A proposição central deste *design*, derivada das questões de pesquisa, é avaliar se a adoção do SIG gera um produto mais seguro sem penalizar o tempo de planejamento e de codificação.

## 5. Seleção

O principal objetivo dessa investigação é fazer com que os requisitos de segurança sejam pensados desde a concepção de um produto de software. Para isso, foi feita uma adaptação das metodologias ágeis Lean Inception e Scrum, incorporando cerimônias bem definidas para a elicitação, implementação e revisão de requisitos de segurança. Nessas etapas, utiliza-se o SIG de segurança estruturado com o NFR Framework, cuja principal contribuição para esta pesquisa é o conceito de *satisficing* aplicado a requisitos não funcionais.

A análise será delimitada às funcionalidades novas desenvolvidas pela equipe acompanhada e às funcionalidades refatoradas por necessidade de correção. Funcionalidades previamente implementadas por outra equipe e que não foram modificadas durante o período do estudo estão fora do escopo da análise, reduzindo a influência de funcionalidades desenvolvidas anteriormente sobre os resultados quantitativos.

A coleta de dados de segurança será realizada por meio de um *pipeline* automatizado no GitHub Actions, executados a cada *Pull Request*, garantindo coleta constante e sem intervenção manual. Paralelamente, os dados de processo serão extraídos do ZenHub.

## 6. Procedimentos e Papéis

O pesquisador atuará de forma pouco intrusiva, como observador, participante e facilitador. Ele orientará a equipe da disciplina de EPS sobre como realizar as novas cerimônias e o NFR Framework, mas a implementação do código e o planejamento das *Sprints* serão feitos pela equipe. O pesquisador será responsável por:

- Facilitar a atividade de detalhamento com o SIG na Lean Inception;
- Orientar a equipe nas primeiras *Sprint Plannings* sobre a revisão de operacionalizações;
- Construir e manter os *pipelines* de verificação de segurança no GitHub Actions;
- Extrair ativamente as métricas do ZenHub e dos relatórios do *pipeline*;
- Verificar a utilização da *label* `security` nas histórias de usuário que possuem critérios de aceitação de segurança;
- Verificar se os critérios de aceitação foram implementados, para realizar a propagação no SIG de segurança.

## 7. Instrumentação e Coleta de Dados

A coleta de dados acontecerá com múltiplas ferramentas para se ter uma maior confiabilidade nos dados das ferramentas, assim segue as ferramentas que serão utilizadas: (i) dados de ferramentas automatizadas no CI/CD (SonarCloud, CodeQL, Trivy, npm audit, Gitleaks, OWASP ZAP), e (ii) métricas nativas do ZenHub.

### 7.1 Pipeline de Verificação (GitHub Actions)

Todos os *jobs* rodam em paralelo a cada *Pull Request* para a *branch* main. Nenhum *job* interrompe os demais; o desenvolvedor recebe o relatório completo de todos os problemas de uma vez. Um *job* final (*Security Gate*) agrega os resultados e decide se o PR pode ser integrado à *branch* main. A *branch protection rule* em main exige que o *job* `security-gate` passe. Os *jobs* são:

1. SAST via SonarCloud;
2. SAST via CodeQL;
3. SCA via npm audit + Trivy;
4. Detecção de segredos via Gitleaks;
5. DAST via OWASP ZAP contra *container* efêmero;
6. *Job* Final: *Security Gate*, que bloqueia o PR se qualquer *job* anterior falhou.

O OWASP ZAP roda contra um *container* efêmero no *runner* do GitHub Actions, dispensando ambiente de *staging*. O ZAP roda apenas nos repositórios que expõem *endpoints* HTTP (Web e BFF); os serviços de *backend* são verificados indiretamente quando o ZAP ataca o BFF.

> Os modelos de *pipeline* estão em [`pipelines/`](../pipelines/).

### 7.2 SonarCloud

O SonarCloud será a principal ferramenta para a coleta de dados de segurança e qualidade. A extração dos dados será focada exclusivamente no código novo introduzido a cada *Pull Request*, garantindo que a análise avalie o esforço incremental e não o histórico. As métricas extraídas alimentam M1 (*Security Rating*) e M2 (Cobertura de Código). O SonarCloud também fornece NCLoC (*Non-Comment Lines of Code*) e vulnerabilidades classificadas por CWE-ID.

### 7.3 CodeQL

O CodeQL complementa o SonarCloud na camada SAST. Realiza análise semântica com *taint tracking*, sendo mais eficaz para detectar fluxos de dados inseguros da entrada do usuário até pontos sensíveis (*sinks*), especialmente injeção SQL, XSS e *path traversal*. Os alertas são publicados na aba *Security* do GitHub em formato SARIF e alimentam a métrica M6.

### 7.4 SCA (npm audit + Trivy)

O npm audit analisa a árvore de dependências de cada repositório Node.js e produz relatório JSON com vulnerabilidades por severidade (*info, low, moderate, high, critical*) e CVE-ID. O Trivy complementa com *scan* do *filesystem*, detectando vulnerabilidades em dependências que o npm audit pode não alcançar. Ambas alimentam a métrica M3.

### 7.5 Gitleaks

O Gitleaks escaneia os *commits* de cada *Pull Request*, utilizando regras de expressões regulares e análise de entropia para detectar segredos (*tokens*, senhas, chaves de API, *strings* de conexão). O relatório SARIF lista cada ocorrência com tipo, arquivo, linha e *commit*. Alimenta a métrica M4.

### 7.6 OWASP ZAP

O OWASP ZAP executa um *baseline* no *frontend* e no BFF, gerando relatório JSON com alertas classificados por risco (*High, Medium, Low, Informational*) e CWE-ID. Alimenta a métrica M5.

### 7.7 ZenHub

A ferramenta ZenHub será utilizada para a avaliação do processo de desenvolvimento. O *workspace* multi-repo agrega os 4 repositórios. A partir dele são extraídos:

1. as *issues* fechadas em cada *release*, segmentadas pela *label* `security`, que alimentam M9;
2. os critérios de aceitação de cada *issue*, que, junto ao registro do pesquisador sobre quais vieram do SIG, alimentam M10;
3. o *Cycle Time* de cada *issue* (tempo desde "In Progress" até "Done"), que permite comparar *cards* com e sem a *label* `security` e alimenta M11;
4. a *label* de cada *card*, que, cruzada com o resultado do *Security Gate* no GitHub Actions para os PRs vinculados, alimenta M12.

### 7.8 NFR Framework

A análise dos requisitos de segurança será conduzida por meio do SIG de segurança. Utilizando o método de propagação de impactos do NFR Framework, as contribuições das operacionalizações serão avaliadas em relação aos *softgoals* de nível superior. Esse processo *bottom-up* ocorrerá ao longo da estrutura do grafo até alcançar o *softgoal* de segurança, determinando se o requisito foi suficientemente atendido ou não. A atualização das propagações de impacto será realizada continuamente pelo pesquisador à medida que as operacionalizações forem desenvolvidas, garantindo a rastreabilidade em tempo real do atendimento aos requisitos. No entanto, a coleta e a avaliação do estado final do grafo ocorrerão no fim da pesquisa.

O SIG é rotulado em dois momentos distintos, que constituem um dos resultados centrais do trabalho:

- **T0 (pós-Lean Inception):** ao final da Lean Inception, o pesquisador registra no SIG o estado das operacionalizações já existentes no projeto e marca com "!" as operacionalizações priorizadas junto com a equipe, que deveriam ser implementadas ou mantidas durante o estudo. Esse é o estado antes da codificação, ou seja, a expectativa teórica.
- **T1 (pós-fase de testes):** ao final do estudo, o pesquisador reavalia cada operacionalização com base no código, na documentação e nas evidências das ferramentas.

A conexão entre ferramentas e *softgoals* é feita pelo CWE-ID: cada alerta do SonarCloud, CodeQL ou ZAP carrega um CWE-ID. O mapeamento entre CWE e SIG é apresentado em [`sig/mapeamento-cwe-sig.md`](../sig/mapeamento-cwe-sig.md).

Em T1, uma operacionalização é rotulada como:

- ***satisficed*** quando foi implementada e não há alertas de severidade alta abertos nos CWEs correspondentes;
- ***weakly satisficed*** quando foi implementada apenas em parte;
- ***denied*** quando foi implementada, mas ainda existem alertas de severidade alta abertos nos CWEs correspondentes, ou quando não foi implementada.

Assim como no *Security Gate*, que bloqueia apenas achados de severidade alta, alertas de menor severidade não alteram o rótulo. Os rótulos são então propagados até os *softgoals* de nível superior. A diferença entre T0 e T1 indica quais *softgoals* foram efetivamente atendidos e quais não.

### 7.9 Papel dos Identificadores CWE-ID e CVE-ID

CWE-ID e CVE-ID são metadados de classificação que cumprem três funções no estudo.

- **Rastreabilidade de vulnerabilidade.** Cada *softgoal* do SIG cobre um conjunto de CWEs. Quando uma ferramenta reporta um alerta com CWE-79, o pesquisador identifica que pertence ao *softgoal* Integridade. Isso permite a propagação de impacto no SIG e a avaliação T0 vs. T1.
- **Filtragem de falsos positivos.** O CWE-ID permite verificar se um alerta é relevante para o contexto, por exemplo uma CWE-327 num repositório que não usa criptografia é falso positivo.
- **Cálculo de M7 (Pontos de Risco).** Cada vulnerabilidade não resolvida vem com CVE-ID (dependências, via npm audit/Trivy) ou CWE-ID (código, via SonarCloud/CodeQL/ZAP). O CVE-ID permite consultar a pontuação CVSS (*Common Vulnerability Scoring System*) na base NVD (*National Vulnerability Database*). Como alertas identificados apenas por CWE-ID não possuem pontuação CVSS na NVD, sua pontuação é obtida a partir da severidade reportada pela ferramenta, conforme detalhado na métrica M7.

## 8. Detalhamento das Métricas

### M1 — Security Rating

Classificação de segurança de A (melhor) a E (pior) atribuída pelo SonarCloud ao código novo de cada PR, baseada na pior severidade de vulnerabilidade encontrada: A = 0 vulnerabilidades, B = ≥1 Minor, C = ≥1 Major, D = ≥1 Critical, E = ≥1 Blocker. Calculada por repositório; o valor do produto é o pior *rating* entre os 4 repositórios. Coleta automática via CI/CD.

Aparo et al. (2023) mostram em seu estudo que o SonarQube possui uma taxa de verdadeiros positivos de 37%, que sobe para 65% quando combinado com o OWASP ZAP. Nocera, Fucci e Scanniello (2025) trazem em seu estudo que a grande maioria (90,94%) dos projetos de código aberto dentro do GitHub que utilizam o SonarCloud fazem a utilização da classificação de segurança do SonarCloud.

### M2 — Cobertura de Código

Percentual das linhas do código novo exercitadas pelos testes automatizados, considerando todo o código novo introduzido pelos *pull requests* da *release*. Granularidade: por repositório e por produto. Agregado ponderado por NCLoC. O SonarCloud ingere o relatório LCOV gerado pelos frameworks de teste com flag `--coverage`. Coleta automática via CI/CD.

Nocera, Fucci e Scanniello (2025) trazem em seu estudo que aproximadamente 77% dos projetos que estão usando SonarCloud utilizam a condição de cobertura de código dentro dos seus *pipelines*. Martínez-Fernández et al. (2018) trazem em seu estudo o Q-Rapids, um modelo para verificar a qualidade de um produto de software, e dentro desse modelo trazem a cobertura de teste como uma métrica do aspecto de Confiabilidade, além de trazer o SonarQube como forma de coleta desse dado.

**Fórmula:** São utilizados os dados de cobertura do SonarCloud, que, segundo Nocera, Fucci e Scanniello (2025), calcula a cobertura combinando linhas e condições. Neste estudo, é utilizada apenas a cobertura de linhas, componente disponível nos dados coletados de todas as análises do SonarCloud. Para cada repositório, os valores são somados em todos os *pull requests* analisados na *release*, de forma que a métrica represente todo o código novo da entrega, e não apenas o último *pull request*.

$$
M2_{\text{repo}} = \frac{\sum_{p} L_C}{\sum_{p} L_{\text{total}}} \times 100
$$

Para o produto, os valores dos repositórios são agregados por média ponderada, forma de agregação também adotada por Martínez-Fernández et al. (2018), com o NCLoC como peso, medida de tamanho que Zhang e Zhang (2024) utilizam como base de normalização.

$$
M2_{\text{produto}} = \frac{\sum_{r=1}^{4}(M2_r \times \text{NCLoC}_r)}{\sum_{r=1}^{4} \text{NCLoC}_r}
$$

Onde $p$ = cada *pull request* do repositório analisado na *release*, $L_C$ = linhas do código novo executadas pelos testes, $L_{\text{total}}$ = linhas executáveis do código novo, $\text{NCLoC}_r$ = linhas de código não comentadas do repositório $r$. *Pull requests* sem código novo a cobrir, como os que alteram apenas testes, documentação ou configuração, não entram no cálculo.

### M3 — Proporção de Dependências Vulneráveis

Proporção de bibliotecas de terceiros com vulnerabilidades conhecidas em relação ao total de bibliotecas em uso. Coleta: `npm audit --json` + Trivy *filesystem scan*, automática via CI/CD.

Cyril e Kumara (2026) mostram em seu estudo que o npm audit obteve precisão de aproximadamente 85% na detecção de vulnerabilidades nas dependências de um projeto Node.js, porém com grande variabilidade e baixo *recall* (aproximadamente 15%). Cruz, Almeida e Oliveira (2023) mostram em seu estudo uma comparação entre ferramentas de análise de vulnerabilidades, e a ferramenta Trivy teve a nota máxima em todos os critérios, junto com outras 3 ferramentas. O estudo também avalia o npm audit, que não teve a melhor nota, mas teve uma nota alta.

**Fórmula:** A fórmula utilizada é a porcentagem de bibliotecas vulneráveis em relação ao total de bibliotecas.

$$
M3 = \frac{D_{\text{vuln}}}{D_{\text{total}}} \times 100
$$

Onde $D_{\text{vuln}}$ = número de bibliotecas distintas com pelo menos uma vulnerabilidade, $D_{\text{total}}$ = número total de bibliotecas.

### M4 — Segredos Expostos

Contagem absoluta de segredos (*tokens*, senhas, chaves de API, *strings* de conexão) detectados nos *commits* de cada PR. Soma de todos os repositórios. Coleta automática via Gitleaks.

Cruz, Almeida e Oliveira (2023) trazem em seu estudo a importância de se fazer a verificação de segredos commitados dentro dos repositórios, e o próprio estudo faz uma comparação das principais ferramentas que fazem esse tipo de análise, e o Gitleaks foi a que teve a melhor avaliação entre as ferramentas.

**Fórmula:** A fórmula utilizada é apenas a soma simples de todos os segredos encontrados pela ferramenta em todos os repositórios.

$$
M4 = \sum_{r=1}^{4} S_r
$$

Onde $S_r$ = número de segredos por repositório.

### M5 — Alertas DAST

Contagem de alertas reportados pelo OWASP ZAP *baseline*, por nível de risco (High, Medium, Low, Informational). União dos relatórios de *frontend* e BFF. Coleta automática via CI/CD.

Cruz, Almeida e Oliveira (2023) em seu estudo fazem a comparação de ferramentas DAST, e a ferramenta recomendada por eles é a OWASP ZAP. Aparo et al. (2023) fizeram um estudo com o OWASP ZAP e mostraram que ele tem uma taxa de verdadeiros positivos de 35%, e os autores trazem a importância da integração de múltiplas ferramentas para melhorar a análise do código.

**Fórmula:** A métrica é a contagem de alertas por nível de risco, conforme reportado pela ferramenta.

$$
M5 = \{n_H, n_M, n_L, n_I\}
$$

Onde $n_H$ = alertas High, $n_M$ = alertas Medium, $n_L$ = alertas Low, $n_I$ = alertas Informational.

### M6 — Alertas CodeQL

Contagem de alertas de segurança reportados pelo CodeQL, por severidade e CWE-ID. Complementa o SonarCloud com análise semântica (*taint tracking*). Coleta automática via CI/CD.

Li et al. (2024) mostram que o CodeQL é a ferramenta que possui o maior número de verdadeiros positivos entre as ferramentas analisadas no estudo. Cyril e Kumara (2026) trazem em seu estudo que o CodeQL tem um melhor desempenho na análise estática de XSS e Injeção de Código, além de terem mostrado que tem 65% de precisão, um *recall* de 40% e o maior *F1-score* de 53% do estudo.

**Fórmula:** A fórmula utilizada é apenas um somatório dos alertas de cada repositório.

$$
M6 = \sum_{r=1}^{4} A_r
$$

Onde $A_r$ = alertas de segurança por repositório.

### M7 — Pontos de Risco no Ambiente

Soma ponderada dos riscos de segurança não resolvidos. Consolidação, pelo pesquisador ao final de cada *release*, das vulnerabilidades não resolvidas reportadas pelo SonarCloud, npm audit, Trivy, OWASP ZAP e CodeQL. Velaga et al. (2026) trazem em seu estudo a importância de se fazer o cálculo das vulnerabilidades encontradas no *pipeline* para ter uma estimativa do risco geral de segurança.

**Fórmula:** É utilizada a fórmula *Points of environmental risk* proposta por Zhang e Zhang (2024), em que $p(i)$ é a pontuação de cada risco. Para vulnerabilidades com CVE-ID, $p(i)$ é a pontuação CVSS base consultada na NVD, como proposto pelos autores no fim do artigo. Para alertas sem CVE-ID, $p(i)$ é obtido pela unificação de riscos proposta por Aparo et al. (2023): a escala de 0 a 10 é dividida em partes iguais de acordo com o número de níveis de severidade de cada ferramenta, e adota-se o valor máximo da faixa correspondente, conforme a Tabela 1. Para o CodeQL, não abordado pelos autores, foi aplicada a mesma regra.

**Tabela 1 — Mapeamento da severidade das ferramentas para a escala de 0 a 10.**

| Ferramenta | Severidade | $p(i)$ |
|---|---|---|
| OWASP ZAP | *Informational* / *Low* / *Medium* / *High* | 2,5 / 5 / 7,5 / 10 |
| SonarCloud | *Info* / *Minor* / *Major* / *Critical* / *Blocker* | 2 / 4 / 6 / 8 / 10 |
| CodeQL | *Low* / *Medium* / *High* / *Critical* | 2,5 / 5 / 7,5 / 10 |

*Fonte: Adaptado de Aparo et al. (2023).*

$$
M7 = \sum_{i=1}^{n} p(i)
$$

Onde $n$ = número de riscos não resolvidos e $p(i)$ = pontuação do risco $i$.

### M8 — Quality Gate Pass Rate

Proporção de PRs que passaram no *Security Gate*. Coleta automática via GitHub Actions. Velaga et al. (2026) trazem em sua pesquisa a análise de eficiência de implantação (*deployment efficiency*), que mostra a taxa de sucesso do *pipeline*.

**Fórmula:** É utilizada uma adaptação da fórmula utilizada por Velaga et al. (2026), considerando PRs no lugar de implantações.

$$
M8(\text{Release}_k) = \frac{P_k}{T_k}
$$

Onde $P_k$ = número de PRs que passaram no *Security Gate* na *Release* $k$, $T_k$ = número total de PRs submetidos na *Release* $k$.

---

As métricas M9 a M12 foram definidas pelo autor especificamente para este estudo, com o objetivo de responder à QP-2. Elas medem a integração do SIG ao processo de desenvolvimento a partir de dados já registrados pela equipe no ZenHub e no GitHub Actions, utilizando apenas proporções e medianas, de forma a manter sua definição simples e verificável.

### M9 — Proporção de Cards com AC de Segurança por Release

Razão entre *issues* fechadas com *label* `security` e total de *issues* fechadas na *release*. Coleta via ZenHub.

**Fórmula:**

$$
M9(\text{Release}_k) = \frac{I_{\text{sec},k}}{I_{\text{total},k}}
$$

Onde $I_{\text{sec},k}$ = *issues* fechadas com *label* `security` na *Release* $k$, $I_{\text{total},k}$ = total de *issues* fechadas na *Release* $k$.

### M10 — Densidade de Critérios de Aceitação de Segurança

Proporção dos ACs que vieram do SIG em relação ao total de ACs nas *issues* fechadas. Coleta via ZenHub + registro do pesquisador.

**Fórmula:**

$$
M10(\text{Release}_k) = \frac{\sum \text{AC}_{\text{sec}}}{\sum \text{AC}_{\text{total}}}
$$

Onde $\text{AC}_{\text{sec}}$ = total de critérios de aceitação que correspondem a uma operacionalização do SIG de Segurança, conforme verificação do pesquisador, e $\text{AC}_{\text{total}}$ = total de critérios de aceitação.

### M11 — Diferença de Cycle Time

Diferencial medido pela mediana do *Cycle Time* entre *cards* com *label* `security` e *cards* sem. O *Cycle Time* de cada *card* é medido desde a sua entrada na coluna *In Progress* do quadro do ZenHub até o seu fechamento, conforme a definição recomendada pela própria ferramenta para o tempo de trabalho ativo (ZENHUB, 2026). Coleta automática via ZenHub.

**Fórmula:**

$$
M11(\text{Release}_k) = \widetilde{CT}_{\text{sec},k} - \widetilde{CT}_{\text{sem},k}
$$

Onde $\widetilde{CT}_{\text{sec},k}$ = mediana do *Cycle Time* das *issues* com a *label* `security` na *Release* $k$, $\widetilde{CT}_{\text{sem},k}$ = mediana do *Cycle Time* das *issues* sem a *label* `security` na *Release* $k$. Valores positivos indicam que os *cards* de segurança levaram mais tempo para serem concluídos.

### M12 — Taxa de Bloqueio de PRs de Segurança

Frequência com que o *Security Gate* bloqueia PRs, comparando PRs de *cards* `security` contra PRs comuns. Coleta via GitHub Actions + ZenHub.

**Fórmula:**

$$
M12_{\text{sec}}(\text{Release}_k) = \frac{B_{\text{sec},k}}{T_{\text{sec},k}} \qquad M12_{\text{sem}}(\text{Release}_k) = \frac{B_{\text{sem},k}}{T_{\text{sem},k}}
$$

Onde $B_{\text{sec},k}$ e $B_{\text{sem},k}$ = PRs bloqueados pelo *Security Gate* na *Release* $k$, vinculados a *cards* com e sem a *label* `security`, respectivamente; $T_{\text{sec},k}$ e $T_{\text{sem},k}$ = total de PRs vinculados a *cards* com e sem a *label* `security` na *Release* $k$.

## 9. Análise

A análise de dados será conduzida pela técnica de adequação ao padrão. Essa técnica consiste em comparar um padrão empírico (o que os dados mostram) com um padrão teórico (o que as proposições preveem). Se os dois padrões coincidem, a proposição é reforçada. Se divergem, investiga-se a causa da divergência.

**Organização dos dados:** Ao final de cada *release*, o pesquisador consolidará uma planilha com os valores das 12 métricas, gerada por *scripts* a partir dos relatórios do GitHub Actions, do SonarCloud e do ZenHub (ver [`scripts/`](../scripts/)). Para a consolidação são utilizadas as seguintes regras:

- As métricas de estado (M1, M2, M3, M5, M6 e M7) utilizam a última execução do *pipeline* de cada repositório na *release*;
- As métricas de fluxo (M4, M8, M9, M10, M11 e M12) contam os eventos que aconteceram dentro da *release*;
- Cada PR pertence à *release* da sua última execução do *pipeline*;
- Execuções canceladas não são consideradas;
- As datas são convertidas para o horário de Brasília (UTC-3).

**Apresentação dos dados:** Cada métrica será apresentada como um gráfico de linha com a *release* no eixo X e o valor da métrica no eixo Y. A trajetória ao longo das *releases* importa tanto quanto o valor final, porque revela se houve aprendizado (curva que melhora continuamente), estagnação (curva plana) ou inconsistência (curva que oscila). Para o SIG, serão apresentados dois grafos: o grafo T0 (com os rótulos esperados atribuídos na Lean Inception) e o grafo T1 (com os rótulos alcançados ao final do estudo, baseados nas evidências das ferramentas via mapeamento CWE-Softgoal).

**Análise de QP-1:** Serão analisadas as curvas de M1 a M8 ao longo das *releases*, verificando se o padrão empírico coincide com o esperado por P1. Além dos valores *release* a *release*, será feita a comparação T0 vs. T1 do SIG: para cada *softgoal*, verifica-se se existem alertas abertos nos CWEs correspondentes. Se um *softgoal* que era esperado como *satisficed* em T0 não atingiu *satisficed* em T1, investiga-se: quais CWEs permanecem abertos? A operacionalização foi implementada? O alerta é falso positivo? Essa investigação por *softgoal* é o que conecta os números das ferramentas ao modelo qualitativo do SIG.

**Análise de QP-2:** Serão analisadas as curvas de M9 a M12 ao longo das *releases*, verificando se o padrão empírico coincide com o esperado por P2. Além das curvas individuais, dois cruzamentos serão realizados: M10 cruzado com M1 (a *release* em que a densidade de ACs de segurança foi maior produziu código com melhor *rating*?) e M12 cruzado com M8 (a taxa de bloqueio caiu ao mesmo tempo em que a taxa de aprovação subiu, sinal de aprendizado da equipe?). Esses cruzamentos revelam se a segurança integrada pelo SIG produziu efeito mensurável ou se os números de processo se moveram independentemente dos números de produto.

## 10. Validade do Plano

As ameaças à validade são organizadas segundo os quatro testes de qualidade de pesquisa social empírica aplicados ao estudo de caso.

### 10.1 Validade de Construto

Para garantir que as métricas meçam o que se propõem a medir, todas as métricas voltadas para a análise de segurança possuem embasamento na literatura, como apresentado na [Seção 8](#8-detalhamento-das-métricas). Além disso, são utilizadas múltiplas ferramentas para a análise dos dados de segurança, conforme indicam Aparo et al. (2023) e Cyril e Kumara (2026). As métricas M9 a M12, por terem sido definidas pelo autor para este estudo, não possuem validação prévia na literatura. Para mitigar essa ameaça, elas foram construídas apenas com proporções e medianas calculadas diretamente sobre os dados do ZenHub e do GitHub Actions, sem ponderações ou interpretações subjetivas, o que permite que qualquer pesquisador reproduza o cálculo a partir dos mesmos dados.

### 10.2 Validade Interna

Para estabelecer que a melhoria de segurança observada é consequência da utilização do SIG e não de fatores externos, adota-se a técnica de adequação ao padrão: os valores das métricas são comparados com os valores esperados nas proposições P1 e P2. Se os valores coincidem, a relação entre SIG e resultado é reforçada. Adicionalmente, a separação de papéis (pesquisador não codifica, não faz *code review*) e a coleta automatizada pelo *pipeline* reduzem o risco de influência do pesquisador sobre os resultados.

### 10.3 Validade Externa

Por se tratar de caso único, os resultados não são generalizáveis estatisticamente, não se pode afirmar que o SIG funciona para todas as equipes. Adota-se a generalização analítica: os resultados são generalizados à teoria, não a populações. A teoria testada (introdução do SIG nas metodologias ágeis gera um produto de software seguro) é a generalização. Se as métricas e análises coletadas confirmarem as proposições P1 e P2, a teoria é reforçada. Pesquisadores futuros poderão replicar este estudo em outros contextos para verificar se a teoria se sustenta e para isso serve o protocolo documentado e o *pipeline* versionado.

### 10.4 Confiabilidade

Para demonstrar que as operações do estudo podem ser repetidas com os mesmos resultados, utiliza-se este protocolo de estudo de caso documentando todos os procedimentos e um repositório para o *pipeline* e os dados coletados durante todo o estudo.

## 11. Limitações do Estudo

A curva de aprendizado do NFR Framework pode ser uma limitação para a aplicação dentro dos grupos da disciplina de EPS, agravada pelo alto volume de atividades da própria matéria e pela complexidade do *framework*. Outra limitação é o curto período de tempo para a execução do estudo de caso. Além disso, mesmo que os projetos sejam realizados para clientes reais, o fato de estarem inseridos dentro da universidade faz com que a dinâmica não seja idêntica à do mercado de trabalho. Assim, como tanto os alunos quanto o pesquisador estão inseridos em um contexto de múltiplas disciplinas e responsabilidades, os resultados obtidos não podem ser generalizados para o contexto do mercado de trabalho. O estudo também não conseguirá calcular o verdadeiro impacto do SIG de Segurança no desenvolvimento do produto, pois não foram encontradas na literatura formas de calcular os impactos de critérios de aceitação dentro de uma história de usuário. Por fim, o número reduzido de *releases* acompanhadas limita a análise de tendências das métricas ao longo do tempo.

Durante a execução do estudo também foram identificadas as seguintes limitações. Os dados do SonarCloud não estão disponíveis para a maior parte da primeira *release*, pois a chave do projeto só foi corrigida em 28/09/2026, uma atividade que era de responsabilidade dos membros da equipe. Além disso, o pesquisador não conseguiu acompanhar as *Sprint Plannings*, pois os dias e horários das cerimônias não foram repassados.

## 12. Relato

O público-alvo deste documento abrange os envolvidos diretos na pesquisa, compostos pelo pesquisador, seus orientadores, os membros da banca avaliadora e os alunos da disciplina de EPS, além de qualquer pessoa interessada na integração de segurança desde a concepção de um produto de software.

## 13. Cronograma

**Tabela 2 — Cronograma do estudo de caso.**

| Período | Atividade |
|---|---|
| 14/09/2026 até 25/09/2026 | Primeiro contato com a equipe, conversas de como seria a participação do pesquisador e o que a equipe de desenvolvimento precisará fazer. |
| 14/09/2026 até 28/09/2026 | Primeira *release* da disciplina, primeiras métricas coletadas. |
| 29/09/2026 até 26/10/2026 | Segunda *release* e coleta contínua. |
| 27/10/2026 até 27/11/2026 | Análise dos dados e escrita dos resultados. |

*Fonte: Autor.*

---

## Referências

APARO, C.; BERNARDESCHI, C.; LETTIERI, G.; LUCATTINI, F.; MONTANARELLA, S. An Analysis System to Test Security of Software on Continuous Integration-Continuous Delivery Pipeline. In: **2023 IEEE European Symposium on Security and Privacy Workshops (EuroS&PW)**. IEEE, 2023. p. 58–67. DOI: [10.1109/EuroSPW59978.2023.00012](https://doi.org/10.1109/EuroSPW59978.2023.00012).

CRUZ, D. B.; ALMEIDA, J. R.; OLIVEIRA, J. L. Open Source Solutions for Vulnerability Assessment: A Comparative Analysis. **IEEE Access**, v. 11, p. 100234–100255, 2023. DOI: [10.1109/ACCESS.2023.3315595](https://doi.org/10.1109/ACCESS.2023.3315595).

CYRIL, H. P.; KUMARA, S. DevSecOps-Driven Security Integration in the Software Development Lifecycle Using CI/CD Pipelines. In: **2026 IEEE 5th International Conference on AI in Cybersecurity (ICAIC)**. IEEE, 2026. DOI: [10.1109/ICAIC67076.2026.11395737](https://doi.org/10.1109/ICAIC67076.2026.11395737).

LI, Z.; LIU, Z.; WONG, W. K.; MA, P.; WANG, S. Evaluating C/C++ Vulnerability Detectability of Query-Based Static Application Security Testing Tools. **IEEE Transactions on Dependable and Secure Computing**, v. 21, n. 5, p. 4600–4618, 2024. DOI: [10.1109/TDSC.2024.3354789](https://doi.org/10.1109/TDSC.2024.3354789).

MARTÍNEZ-FERNÁNDEZ, S.; JEDLITSCHKA, A.; GUZMÁN, L.; VOLLMER, A. M. A Quality Model for Actionable Analytics in Rapid Software Development. In: **2018 44th Euromicro Conference on Software Engineering and Advanced Applications (SEAA)**. IEEE, 2018. p. 370–377. DOI: [10.1109/SEAA.2018.00067](https://doi.org/10.1109/SEAA.2018.00067).

NOCERA, S.; FUCCI, D.; SCANNIELLO, G. Dealing with SonarQube Cloud: Initial Results from a Mining Software Repository Study. In: **2025 ACM/IEEE International Symposium on Empirical Software Engineering and Measurement (ESEM)**. IEEE, 2025. p. 372–378. DOI: [10.1109/ESEM64174.2025.00035](https://doi.org/10.1109/ESEM64174.2025.00035).

VELAGA, D.; KANNEGANTI, R. K.; CHAVA, S. C.; GUPTA, A.; PONAKA, K.; MUKHI, N. DevSecOps-Driven Software Engineering for Secure and Rapid Deployment. In: **2026 International Conference on Computing Theory and Wireless Communications (ICCTWC)**. IEEE, 2026. p. 1–8. DOI: [10.1109/ICCTWC68241.2026.11583617](https://doi.org/10.1109/ICCTWC68241.2026.11583617).

ZENHUB. **Lead/Cycle time**. Documentação do ZenHub, 2026. Disponível em: <https://support.zenhub.com/article/lead-cycle-time>. Acesso em: 12 nov. 2026.

ZHANG, J. Y.; ZHANG, Y. Quantitative DevSecOps Metrics for Cloud-Based Web Microservices. **IEEE Access**, v. 12, p. 160317–160342, 2024. DOI: [10.1109/ACCESS.2024.3486314](https://doi.org/10.1109/ACCESS.2024.3486314).

> A bibliografia completa do trabalho, em BibTeX, está em [`referencias.bib`](../referencias.bib).
