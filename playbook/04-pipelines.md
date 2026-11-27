# 4. *Pipelines* de Verificação

Cada repositório do projeto recebe um *workflow* do GitHub Actions que verifica a segurança do código a cada *pull request* para a *branch* `main`. O *pipeline* tem duas funções: impedir que código com problemas graves de segurança seja integrado e gerar os dados das métricas do estudo ([05-coleta-e-metricas.md](05-coleta-e-metricas.md)).

## Estrutura

Todos os *jobs* de análise rodam **em paralelo**, para que nenhum interrompa os demais e a equipe receba o resultado completo de uma vez. Ao final, o *job* ***Security Gate*** avalia os resultados e falha se qualquer *job* anterior falhou. Uma regra de proteção na *branch* `main` exige que o *Security Gate* passe para o PR ser integrado.

```
                  ┌─ SAST - SonarCloud ──────┐
                  ├─ SAST - CodeQL ──────────┤
pull_request ───▶ ├─ SCA - npm audit + Trivy ┼──▶ Security Gate ──▶ merge na main
 (main)           ├─ Secrets - Gitleaks ─────┤
                  └─ DAST - OWASP ZAP* ──────┘
                     * apenas Web e BFF
```

| *Job* | Ferramenta | O que verifica | Bloqueia o PR quando | Métrica |
|---|---|---|---|---|
| SAST | SonarCloud | Análise estática do código novo do PR, incluindo vulnerabilidades e cobertura de testes | O *Quality Gate* configurado no SonarCloud é reprovado | M1, M2 |
| SAST | CodeQL | Análise semântica com rastreamento de fluxo de dados (*taint tracking*) | Há achado com *security-severity* ≥ 7,0 (*High* ou *Critical*) | M6 |
| SCA | npm audit e Trivy | Vulnerabilidades conhecidas nas dependências | Qualquer uma das ferramentas encontra vulnerabilidade *High* ou *Critical* | M3 |
| Segredos | Gitleaks | Segredos expostos nos *commits* do PR | Qualquer segredo é encontrado | M4 |
| DAST | OWASP ZAP | Varredura dinâmica e autenticada da aplicação em execução | Há alerta de risco *High* | M5 |
| *Security Gate* | GitHub Actions | Resultado de todos os *jobs* anteriores | Qualquer *job* anterior não termina com sucesso | M8 |

A métrica M7 é calculada a partir dos relatórios de todas as ferramentas.

## Os dois modelos

| Arquivo | Repositório | Modelo |
|---|---|---|
| [`security-gate-web.yml`](../pipelines/security-gate-web.yml) | Web (frontend) | Com DAST: o ZAP analisa o frontend e a API do BFF |
| [`security-gate-bff.yml`](../pipelines/security-gate-bff.yml) | BFF | Com DAST: o ZAP analisa apenas a API |
| [`security-gate-usuario.yml`](../pipelines/security-gate-usuario.yml) | Usuario-service | Sem DAST |
| [`securitu-gatequiz.yml`](../pipelines/securitu-gatequiz.yml) | Quiz-service | Sem DAST |

Os serviços de *backend* não expõem *endpoints* HTTP diretamente: eles são acessados por meio do BFF e são verificados de forma indireta quando o ZAP analisa a API do BFF.

### Como funciona o DAST sem ambiente de homologação

O projeto não tinha ambiente de homologação, então o próprio *pipeline* sobe uma instância temporária da aplicação no executor do GitHub Actions:

1. Clona os repositórios dos serviços dos quais a aplicação depende.
2. Gera segredos efêmeros (chave do JWT e *token* interno), mascarados no log.
3. Sobe com Docker Compose o banco PostgreSQL, os serviços, o BFF e o frontend, e aguarda os *healthchecks*. O banco é populado pelo *seed* do Quiz-service.
4. Busca no banco o ID do usuário administrador e gera um JWT de teste.
5. Roda o ZAP *baseline* com um *replacer* que injeta o cabeçalho `Authorization` em todas as requisições, para que as **rotas protegidas também sejam analisadas**.
6. Publica os relatórios como artefatos, conta os alertas *High* e derruba o ambiente.

## Como adaptar para outro projeto

1. **Copie o modelo** adequado para `.github/workflows/tcc-security-gate.yml` em cada repositório. Mantenha esse nome se for usar os [*scripts* de coleta](../scripts/), que procuram as execuções por ele.
2. **Configure o SonarCloud:**
   - crie o projeto e confira a propriedade `sonar.projectKey` do arquivo `sonar-project.properties`;
   - adicione o segredo `SONAR_TOKEN` no repositório.

   No estudo de caso, a chave do projeto estava desatualizada, e a primeira *release* ficou quase sem análises. **Confira no primeiro PR se o *job* do SonarCloud realmente analisou o código.**
3. **Ajuste o DAST** (modelos Web e BFF): URLs dos repositórios clonados, variáveis de ambiente dos serviços, comando de inicialização, e-mail do usuário administrador e as URLs analisadas pelo ZAP.
4. **Ajuste as etapas de build e teste** às da equipe: versão do Node.js, comandos de teste com cobertura (`--coverage`) e etapas como o `prisma generate`.
5. **Ative a proteção da *branch* `main`** e exija o *status check* "Security Gate".

As *actions* de terceiros estão fixadas por *hash* de *commit*, e o binário do Gitleaks é verificado por SHA-256. Mantenha essa prática ao atualizar as versões.

## Onde ficam os resultados

| Resultado | Local | Atenção |
|---|---|---|
| Alertas do CodeQL, do Trivy e do Gitleaks | Aba *Security* do GitHub (SARIF) | No estudo, algumas análises do CodeQL não trouxeram os achados. O número de achados *High*/*Critical* também é impresso no log do *job* (`Achados CodeQL High/Critical: N`) |
| Análises do código novo | SonarCloud | O SonarCloud pode apagar análises de PRs inativos |
| Relatórios do npm audit e do ZAP | Artefatos de cada execução | **Expiram em 30 dias** |
| Resumo do *Security Gate* | Resumo da execução no GitHub Actions | |

Por causa desses prazos, rode os [*scripts* de *backup*](../scripts/README.md) durante o estudo, e não só no final.
