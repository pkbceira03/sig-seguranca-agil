# Pipelines de verificação de segurança

*Workflows* do GitHub Actions utilizados no estudo de caso para verificar a segurança do código a cada *pull request* e coletar os dados das métricas M1 a M8 do [protocolo](../protocolo/protocolo-estudo-de-caso.md#8-detalhamento-das-métricas). Embora tenham sido construídos para o projeto estudado, eles podem ser utilizados como base em outros projetos Node.js/TypeScript.

Há um arquivo por repositório do projeto, em dois modelos: **com DAST**, para os repositórios que expõem *endpoints* HTTP, e **sem DAST**, para os serviços de *backend*.

| Arquivo | Repositório | Modelo | Alvo do OWASP ZAP |
|---|---|---|---|
| [`security-gate-web.yml`](security-gate-web.yml) | Web (frontend React/Vite) | Com DAST | Frontend (`localhost:8080`) e API do BFF (`localhost:4000/api/v1`) |
| [`security-gate-bff.yml`](security-gate-bff.yml) | BFF | Com DAST | API do BFF (`localhost:4000/api/v1`) |
| [`security-gate-usuario.yml`](security-gate-usuario.yml) | Usuario-service | Sem DAST | — |
| [`securitu-gatequiz.yml`](securitu-gatequiz.yml) | Quiz-service | Sem DAST | — |

Os serviços de *backend* não são acessados diretamente pelo usuário. Eles são verificados de forma indireta quando o ZAP analisa a API do BFF.

## Estrutura

Todos os *jobs* de análise rodam **em paralelo**, para que nenhum interrompa os demais e a equipe receba o resultado completo de uma vez. Ao final, o *job* **Security Gate** avalia o resultado de todos e falha se qualquer um deles não terminou com sucesso. Uma regra de proteção na *branch* `main` exige que o Security Gate passe para o PR ser integrado.

```
                  ┌─ SAST - SonarCloud ──────┐
                  ├─ SAST - CodeQL ──────────┤
pull_request ───▶ ├─ SCA - npm audit + Trivy ┼──▶ Security Gate ──▶ merge na main
 (main)           ├─ Secrets - Gitleaks ─────┤
                  └─ DAST - OWASP ZAP* ──────┘
                     * apenas Web e BFF
```

Configuração comum aos quatro arquivos:

| Item | Valor | Por quê |
|---|---|---|
| Nome do *workflow* | `TCC - Security Gate` | Os [*scripts* de coleta](../scripts/) procuram as execuções pelo arquivo `tcc-security-gate.yml` |
| Gatilho | `pull_request` para a `main` | A verificação acontece antes da integração |
| Permissões | `contents: read`, `security-events: write`, `actions: read` | Mínimo necessário para ler o código e publicar os SARIF na aba *Security* |
| Concorrência | Um grupo por PR, com `cancel-in-progress` | Um novo *push* cancela a execução anterior do mesmo PR. Por isso as métricas desconsideram execuções canceladas |

## *Jobs*

| *Job* | Ferramenta | Bloqueia o PR quando | Saída | Métrica |
|---|---|---|---|---|
| `sast-sonar` | SonarCloud | O *Quality Gate* configurado no SonarCloud é reprovado | Análise no SonarCloud | M1, M2 |
| `sast-codeql` | CodeQL | Há achado com *security-severity* ≥ 7,0 (*High* ou *Critical*) | SARIF na aba *Security* e contagem no log | M6 |
| `sca` | npm audit e Trivy | Qualquer uma das ferramentas encontra vulnerabilidade *High* ou *Critical* | Artefato `npm-audit-report` e SARIF do Trivy | M3 |
| `secrets-scan` | Gitleaks | Qualquer segredo é encontrado nos *commits* do PR | SARIF na aba *Security* | M4 |
| `dast-zap` | OWASP ZAP | Há alerta de risco *High* | Artefato com os relatórios do ZAP | M5 |
| `security-gate` | GitHub Actions | Qualquer *job* anterior não termina com `success` | Tabela no resumo da execução | M8 |

A M7 (pontos de risco) é calculada a partir dos relatórios de todas as ferramentas.

### SAST - SonarCloud

Instala as dependências, roda os testes com cobertura (`--coverage`) e envia o código e o relatório LCOV ao SonarCloud. Em seguida, aguarda até 5 minutos o resultado do *Quality Gate* do projeto, que é o que decide se o *job* passa.

- **Web:** o *build* e os testes rodam com `|| true`, ou seja, uma falha nos testes não reprova o *job*. Só o *Quality Gate* reprova.
- **BFF:** roda `prisma generate` quando existe `prisma/schema.prisma`, e uma falha nos testes reprova o *job*.
- **Usuario-service e Quiz-service:** sobem um PostgreSQL 16 como *service container*, aplicam o esquema com `prisma db push` e rodam os testes contra esse banco.

### SAST - CodeQL

Analisa o código JavaScript/TypeScript com o conjunto de consultas `security-and-quality`, sem etapa de compilação (`build-mode: none`). Depois da análise, um passo com `jq` lê os SARIF gerados, cruza cada resultado com a *security-severity* da regra e conta os achados com nota ≥ 7,0. O total é impresso no log (`Achados CodeQL High/Critical: N`), e o *job* falha se for maior que zero.

No estudo, algumas análises publicadas na aba *Security* não trouxeram os achados. Nesses casos, o número foi lido nessa linha do log e registrado em [`scripts/manual/codeql_log.csv`](../scripts/manual/codeql_log.csv).

### SCA - npm audit + Trivy

- `npm audit --audit-level=high` verifica a árvore de dependências. O relatório completo (`npm audit --json`) é publicado como artefato `npm-audit-report`, com retenção de 30 dias.
- O Trivy faz uma varredura do *filesystem* com severidade `HIGH,CRITICAL` e publica o SARIF na aba *Security*, na categoria `trivy-fs`.

As duas etapas rodam com `continue-on-error`, para que uma não impeça a outra de rodar. Um passo final reprova o *job* se qualquer uma das duas tiver encontrado vulnerabilidades.

### Secrets - Gitleaks

Baixa o Gitleaks 8.30.1, confere o binário por SHA-256 e analisa **apenas os *commits* do PR**, do *commit* base até o *head*. Os segredos encontrados são ocultados no log (`--redact`), e o relatório SARIF vai para a aba *Security*, na categoria `gitleaks`.

### DAST - OWASP ZAP

O projeto não tinha ambiente de homologação, então o próprio *job* sobe uma instância temporária da aplicação no executor do GitHub Actions:

1. **Clona os serviços** dos quais a aplicação depende: Usuario-service e Quiz-service, e também o BFF no caso do Web.
2. **Gera segredos efêmeros** com `openssl rand` (chave do JWT e *token* interno), mascarados no log.
3. **Cria e sobe um `docker-compose`** com:
   - PostgreSQL 16, com um banco para cada serviço;
   - um *nginx* que responde no lugar do MinIO;
   - os serviços;
   - o BFF, na porta 4000;
   - no Web, o frontend, compilado com um `Dockerfile.dast` e servido por *nginx* na porta 8080.

   O Quiz-service aplica as *migrations* e roda o *seed* ao iniciar. O *job* espera todos os *healthchecks* ficarem saudáveis.
4. **Busca no banco o ID do usuário administrador** (`admin@anatoquizup.com`) e assina um JWT de teste com a chave efêmera.
5. **Roda o ZAP *baseline*** (`ghcr.io/zaproxy/zaproxy:stable`) com um *replacer* que injeta `Authorization: Bearer <token>` em todas as requisições, para que as **rotas protegidas também sejam analisadas**. O arquivo com o *token* é apagado logo depois.
6. **Publica os relatórios** (HTML, JSON e Markdown) como artefato, com retenção de 30 dias, **conta os alertas *High*** (`riskcode == 3`) e derruba o ambiente com `docker compose down -v`.

Se a aplicação não subir, o *job* imprime os logs dos contêineres para facilitar o diagnóstico.

Diferenças entre os dois arquivos com DAST:

| | Web | BFF |
|---|---|---|
| Alvos do ZAP | Frontend (com regras *alpha*, `-a`) e API do BFF | API do BFF |
| Artefato | `zap-dast-report`, com as pastas `frontend/` e `bff/` | `zap-report` |
| Código de saída do ZAP | Registrado, mas não usado. Só os alertas *High* reprovam | Também reprova se o ZAP terminar com código 1 ou 3 |
| Tempo limite do *job* | 45 minutos | 30 minutos |

### Security Gate

Roda sempre (`if: always()`), mesmo que algum *job* anterior falhe. Ele lê o resultado de cada *job*, escreve uma tabela no resumo da execução e falha se algum resultado for diferente de `success`, incluindo `cancelled` e `skipped`.

## Pré-requisitos

| Item | Onde configurar | Observação |
|---|---|---|
| Projeto no SonarCloud | SonarCloud | A propriedade `sonar.projectKey` do `sonar-project.properties` do repositório precisa bater com a chave do projeto |
| Segredo `SONAR_TOKEN` | *Settings → Secrets and variables → Actions* do repositório | Usado pelos dois passos do SonarCloud |
| Regra de proteção da `main` | *Settings → Branches* | Exigir o *status check* **Security Gate** |
| GitHub Advanced Security / *code scanning* | *Settings → Code security* | Necessário para publicar os SARIF na aba *Security*. Já vem habilitado em repositórios públicos |
| Arquivo `.nvmrc` | Raiz do repositório | Usado pelos modelos do BFF, do Usuario-service e do Quiz-service. O Web usa Node.js 20 fixo |

O `GITHUB_TOKEN` é fornecido automaticamente pelo GitHub Actions.

## Como usar em outro projeto

1. Copie o modelo adequado para `.github/workflows/tcc-security-gate.yml` em cada repositório.
2. Configure os [pré-requisitos](#pré-requisitos).
3. Ajuste as etapas de instalação, *build* e testes aos comandos do projeto.
4. Nos modelos com DAST, ajuste:
   - as URLs dos repositórios clonados;
   - as variáveis de ambiente de cada serviço no `docker-compose`;
   - o comando de inicialização e o *seed*;
   - o e-mail do usuário administrador e as declarações (*claims*) do JWT;
   - as URLs analisadas pelo ZAP.
5. Abra um PR de teste e confira se **todos os *jobs* realmente analisaram o código**. No estudo, a chave do SonarCloud estava desatualizada, e o *job* falhou em quase toda a primeira *release* sem analisar nada.

As *actions* de terceiros estão fixadas por *hash* de *commit*, e não por *tag*. Mantenha essa prática ao atualizar as versões.

## Onde ficam os resultados

| Resultado | Local | Prazo |
|---|---|---|
| Alertas do CodeQL, do Trivy e do Gitleaks | Aba *Security* do repositório | Permanente, enquanto o alerta existir |
| Análises do código novo de cada PR | SonarCloud | Análises de PRs inativos podem ser apagadas |
| Relatórios do npm audit e do ZAP | Artefatos de cada execução | **30 dias** |
| Resultado de cada *job* e resumo do Security Gate | Página da execução no GitHub Actions | Conforme a retenção de *logs* do repositório |

Por causa desses prazos, os [*scripts* de *backup*](../scripts/README.md) devem ser executados durante o estudo, e não só no final.

O passo a passo de uso dos *pipelines* dentro da abordagem está no [playbook](../playbook/04-pipelines.md).
