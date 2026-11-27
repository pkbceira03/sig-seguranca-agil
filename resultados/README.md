# Resultados

Dados consolidados do estudo de caso, gerados pelos [scripts de coleta e processamento](../scripts/). Esta pasta contém apenas os dados. A análise e a discussão dos resultados estão no TCC.

| Arquivo | Conteúdo |
|---|---|
| `metricas-por-release.xlsx` | Métricas M1 a M12 por *release* e por repositório, com os dados intermediários usados no cálculo |

O resultado qualitativo do estudo, a comparação do SIG de segurança entre T0 e T1, está em [`sig/sig-situacao-atual.md`](../sig/sig-situacao-atual.md).

## Como a planilha foi gerada

```bash
cd scripts
./coletar-tudo.sh
./backup-pr-commits.sh
./backup-sonar-retroativo.sh
python3 processar_metricas.py
```

O passo a passo, os pré-requisitos e os arquivos manuais estão descritos em [`scripts/README.md`](../scripts/README.md).

## Períodos

| *Release* | Início | Fim |
|---|---|---|
| R1 | 14/09/2026 | 28/09/2026 |
| R2 | 29/09/2026 | 26/10/2026 |
| R3 | 27/10/2026 | 13/11/2026 |

As datas são inclusivas e estão no horário de Brasília. Não houve execuções do *pipeline* na R3.

## Abas da planilha

| Aba | Uma linha por | Conteúdo |
|---|---|---|
| `resumo_produto` | *release* | Valor de cada métrica para o produto (os 4 repositórios juntos). É a aba principal |
| `resumo_repositorio` | *release* × repositório | Métricas de cada repositório (Web, BFF, Usuario-Service, Quiz-Service) |
| `periodos` | *release* | Datas de início e fim de cada *release* |
| `prs` | *pull request* | *Release*, número de execuções, resultado no *Security Gate*, *issues* vinculadas e se a *issue* é de segurança |
| `runs` | execução do *pipeline* | Resultado de cada *job* e números brutos de cada ferramenta (CodeQL, Gitleaks, Trivy, npm audit, ZAP) |
| `sonar` | análise do SonarCloud | *Security Rating*, cobertura do código novo, NCLoC e vulnerabilidades de cada PR. A coluna `fonte` indica se a análise é `original` ou `retroativa` |
| `issues` | *issue* (história de usuário) | *Labels*, critérios de aceitação (total e vindos do SIG), datas e *Cycle Time* |
| `achados_cwe` | alerta | Cada alerta reportado pelas ferramentas, com severidade e CWE. Base para o mapeamento CWE → SIG |
| `zenhub_eventos` | evento do ZenHub | Movimentações dos *cards* entre as colunas do quadro, usadas no *Cycle Time* |
| `qualidade_dados` | métrica × repositório | Status da coleta de cada métrica (se houve dado ou não), para identificar lacunas |

## Como ler as colunas

As colunas das abas de resumo começam pelo código da métrica no [protocolo](../protocolo/protocolo-estudo-de-caso.md#8-detalhamento-das-métricas), por exemplo `M1_security_rating_pior` ou `M8_taxa_aprovacao`. Algumas métricas aparecem em mais de uma versão:

| Coluna | Significado |
|---|---|
| `M2_cobertura` | Cobertura do código novo do último PR da *release* que tinha código a cobrir |
| `M2_cobertura_release` | Cobertura de todo o código novo da *release*: linhas cobertas ÷ linhas a cobrir, somadas em todos os PRs analisados. É a forma definida no protocolo |
| `M7_pontos_risco_preliminar` | Pontos de risco calculados com os alertas disponíveis nas análises salvas |
| `M7_com_codeql_high` / `M7_com_codeql_critical` | M7 somando os achados do CodeQL lidos no log do *job*, contados como *high* (7,5) ou como *critical* (10), quando a análise salva não trouxe os resultados |
| `M11_diferenca_cycle_time_dias` | Diferença de *Cycle Time* pelo histórico do ZenHub |
| `M11_commits_diferenca_dias` | Diferença de *Cycle Time* pelos *commits*: do primeiro *commit* dos PRs ligados à *issue* até o fechamento |
| `M11_combinado_diferenca_dias` | Usa o ZenHub quando existe e, se não existir, os *commits* |
| sufixo `_pesquisador` | Versão em que a *issue* é considerada de segurança quando tem pelo menos um critério de aceitação vindo do SIG, em vez de depender da *label* `security` colocada pela equipe |
| prefixo `sem_dado_` | Indica as métricas que ficaram sem dado em algum repositório naquela *release* |

Observações gerais:

- M3, M8, M9, M10 e M12 são proporções entre 0 e 1. No protocolo, a M3 é definida em percentual (× 100).
- M11 está em dias. Valores positivos indicam que os *cards* de segurança levaram mais tempo.
- As datas estão no horário de Brasília.

## Lacunas conhecidas nos dados

- **SonarCloud na R1:** a chave do projeto só foi corrigida em 28/09/2026. Os PRs da R1 sem análise na época foram analisados depois, de forma retroativa (coluna `fonte = retroativa` na aba `sonar`).
- **CodeQL:** em algumas execuções, a análise salva no GitHub não trouxe os resultados, e o número de achados foi lido no log do *job*. Por isso a M7 aparece em duas versões.
- A aba `qualidade_dados` lista, por métrica e por repositório, onde houve dado e onde não houve.
