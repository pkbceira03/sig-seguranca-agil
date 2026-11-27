# Scripts de coleta e processamento das métricas

Scripts usados para coletar os dados do estudo de caso e calcular as métricas M1 a M12 descritas no [protocolo](../protocolo/protocolo-estudo-de-caso.md#8-detalhamento-das-métricas).

O processo tem duas etapas, sempre nesta ordem:

1. **Coleta (`backup-*.sh`):** baixa os dados brutos do GitHub, do SonarCloud e do ZenHub para a pasta `./backup`, sem calcular nada.
2. **Processamento (`processar_metricas.py`):** lê só a pasta `./backup` e os arquivos de `./manual` e gera a planilha `metricas-por-release.xlsx`.

Como o processamento não acessa a internet, ele pode ser executado quantas vezes for preciso, mesmo depois que os dados expirarem nas plataformas.

```
GitHub ──┐
Sonar ───┼──> backup-*.sh ──> ./backup/ ──┐
ZenHub ──┘                                ├──> processar_metricas.py ──> metricas-por-release.xlsx
                          ./manual/*.csv ─┘
```

## Pré-requisitos

| Ferramenta | Usada por | Observação |
|---|---|---|
| [`gh`](https://cli.github.com/) | `backup-github.sh`, `backup-pr-commits.sh`, `backup-zenhub.sh` | Autenticar antes com `gh auth login` |
| `jq` e `curl` | todos os `backup-*.sh` | |
| Python 3 + `pandas` + `openpyxl` | `processar_metricas.py` | `pip install pandas openpyxl` |
| `ZENHUB_TOKEN` | `backup-zenhub.sh` | Obrigatório. Gerado em ZenHub → Dashboard → API → *Personal API Key* |
| `SONAR_TOKEN` | `backup-sonar.sh`, `backup-sonar-retroativo.sh` | Opcional: os projetos são públicos |

Os tokens são lidos de variáveis de ambiente e nunca ficam gravados nos scripts:

```bash
export ZENHUB_TOKEN="sua_chave_do_zenhub"
export SONAR_TOKEN="seu_token_do_sonarcloud"   # opcional
```

## Como executar

Para a coleta completa e a geração da planilha:

```bash
cd scripts
./coletar-tudo.sh
```

O `coletar-tudo.sh` executa, em ordem, `backup-github.sh`, `backup-sonar.sh`, `backup-zenhub.sh` (pulado se `ZENHUB_TOKEN` não estiver definido) e `processar_metricas.py`.

Dois scripts **não** fazem parte do `coletar-tudo.sh` e devem ser executados à parte, antes do `processar_metricas.py`, quando forem necessários:

```bash
./backup-pr-commits.sh          # commits dos PRs (M11 pelos commits)
./backup-sonar-retroativo.sh    # análises retroativas do SonarCloud (R1)
python3 processar_metricas.py
```

Todos os scripts de coleta podem ser executados várias vezes: o que já foi baixado não é baixado de novo.

> **Rode a coleta o quanto antes.** Os artefatos das execuções do GitHub Actions (relatórios do npm audit e do ZAP) expiram em 30 dias, e o SonarCloud pode apagar análises de PRs inativos.

## Scripts

| Script | O que faz | Saída |
|---|---|---|
| `coletar-tudo.sh` | Executa a coleta completa e o processamento, na ordem certa | — |
| `backup-github.sh` | Baixa as execuções do workflow `tcc-security-gate.yml`, os resultados de cada *job*, os artefatos (npm audit, ZAP), as análises e os SARIF da aba *Security* (CodeQL, Trivy, Gitleaks), os alertas da *branch* principal, os PRs e as *issues* do repositório Doc (com os critérios de aceitação) | `backup/github/<repositorio>/` |
| `backup-pr-commits.sh` | Baixa os *commits* de cada PR, usados no cálculo complementar do *Cycle Time* (M11): do primeiro *commit* dos PRs ligados à *issue* até o fechamento da *issue* | `backup/github/<repositorio>/pr-commits/<pr>.json` |
| `backup-sonar.sh` | Baixa as métricas do código novo de cada PR (M1, M2, NCLoC), as vulnerabilidades com tags de CWE e o histórico da *branch* principal | `backup/sonar/<repositorio>/` |
| `backup-sonar-retroativo.sh` | Baixa as análises refeitas nos *forks* para os PRs da R1 que ficaram sem análise na época (a chave do projeto só foi corrigida em 28/09/2026). Grava no mesmo formato do `backup-sonar.sh` | `backup/sonar-retroativo/<repositorio>/` |
| `backup-zenhub.sh` | Baixa o histórico de eventos (`timelineItems`) de cada *issue* no ZenHub, com as movimentações entre as colunas do quadro, usado no *Cycle Time* (M11). Depende do `issues.json` gerado pelo `backup-github.sh` | `backup/zenhub/issue-<numero>.json` |
| `processar_metricas.py` | Calcula as métricas por *release* e por repositório a partir de `./backup` e `./manual` | `metricas-por-release.xlsx` |

A planilha é gerada dentro de `scripts/`. A versão final do estudo está em [`resultados/`](../resultados/), onde também estão descritas as abas e colunas.

## Arquivos manuais (`manual/`)

Alguns dados não podem ser extraídos automaticamente e são registrados pelo pesquisador em arquivos CSV.

| Arquivo | Colunas | Obrigatório? | Para que serve |
|---|---|---|---|
| `ac_sig.csv` | `issue,n_ac_sig` | Sim, para a M10 | Número de critérios de aceitação de cada *issue* que vieram do SIG. Também define a classificação do pesquisador: uma *issue* é de segurança quando `n_ac_sig > 0` (colunas `_pesquisador` da planilha) |
| `cenarios.csv` | `issue,n_cenarios` | Não | Corrige o total de critérios de aceitação de uma *issue* quando a contagem automática a partir do texto erra |
| `vinculos.csv` | `repositorio,pr,issues` | Não | Liga um PR a uma ou mais *issues* quando o PR não cita a *issue*. `repositorio` é `Web`, `BFF`, `Usuario-Service` ou `Quiz-Service`; as *issues* são separadas por espaço |
| `codeql_log.csv` | `repositorio,run_id,achados_high_critical` | Não | Número de achados High/Critical lido no log do *job* do CodeQL (linha `Achados CodeQL High/Critical: N`), para execuções em que a análise salva no GitHub não trouxe os resultados |
| `cycle_time.csv` | `issue,cycle_time_dias` | Não | Substitui o *Cycle Time* calculado a partir do ZenHub. Não foi usado neste estudo |

## Configuração

Os valores abaixo estão fixos no início de cada script e precisam ser ajustados para replicar o estudo em outro projeto.

| Onde | Variável | O que define |
|---|---|---|
| `backup-github.sh`, `backup-pr-commits.sh`, `backup-zenhub.sh` | `ORG`, `REPOS`, `DOC_REPO`, `WORKFLOW` | Organização, repositórios de código, repositório das histórias de usuário e nome do workflow do *Security Gate* |
| `backup-sonar.sh`, `backup-sonar-retroativo.sh` | `KEYS` | Chave de cada projeto no SonarCloud (`sonar.projectKey`) |
| `backup-sonar.sh` | `DESDE` | Data a partir da qual as análises são consideradas |
| `processar_metricas.py` | `PERIODOS` | Início e fim de cada *release* (datas inclusivas, horário de Brasília) |
| `processar_metricas.py` | `REPOS`, `REPOS_DAST` | Nomes curtos dos repositórios e quais deles passam pelo ZAP |
| `processar_metricas.py` | `LABEL_SEGURANCA` | *Label* que marca os *cards* de segurança (`security`) |
| `processar_metricas.py` | `PIPELINES_INICIO`, `PIPELINES_FIM` | Nomes das colunas do quadro do ZenHub que marcam o início e o fim do *Cycle Time* |
| `processar_metricas.py` | `P_ZAP`, `P_SONAR`, `P_CODEQL`, `P_NPM` | Pontuação de cada severidade usada na M7 (Tabela 1 do protocolo) |

## Regras de cálculo

As regras de consolidação seguem a Seção 9 do [protocolo](../protocolo/protocolo-estudo-de-caso.md#9-análise):

- **Métricas de estado** (M1, M2, M3, M5, M6, M7): valor da última execução de cada repositório dentro da *release*.
- **Métricas de fluxo** (M4, M8, M9 a M12): eventos ocorridos dentro da *release*.
- Cada PR pertence à *release* da sua última execução do *pipeline*.
- Execuções canceladas não são consideradas.
- Datas convertidas de UTC para o horário de Brasília (UTC-3).

Detalhes adicionais do script:

- **M3 e M7:** uma vulnerabilidade do Trivy não é contada de novo quando o pacote já foi reportado pelo npm audit. O total de dependências (denominador da M3) vem do npm audit.
- **SonarCloud na R1:** os PRs sem análise na época usam a análise retroativa. A análise original sempre tem prioridade.
- **M9, M11 e M12** são calculadas em duas versões: pela *label* `security` registrada pela equipe e pela classificação do pesquisador (`manual/ac_sig.csv`).
- **M11** é calculada de três formas: pelo histórico do ZenHub, pelos *commits* dos PRs e de forma combinada (ZenHub quando existe e, se não existir, pelos *commits*).
