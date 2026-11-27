# 5. Coleta e Métricas

A abordagem é avaliada em duas frentes: o **efeito no produto**, ou seja, se o software ficou mais seguro, e o **efeito no processo**, ou seja, quanto a segurança custou à equipe em esforço, tempo e bloqueios. Além das métricas, o SIG é rotulado no início e no fim do estudo para comparar o que foi planejado com o que foi entregue.

As definições completas, as fórmulas e a fundamentação de cada métrica estão na [Seção 8 do protocolo](../protocolo/protocolo-estudo-de-caso.md#8-detalhamento-das-métricas).

## Métricas de produto (M1 a M8)

| Métrica | O que mede | Fonte | Esperado |
|---|---|---|---|
| **M1** *Security Rating* | Nota de A a E do código novo de cada PR; o produto recebe a pior nota entre os repositórios | SonarCloud | A em todos os repositórios |
| **M2** Cobertura de código | % das linhas do código novo da *release* exercitadas pelos testes, ponderada por NCLoC no produto | SonarCloud | ≥ 80% |
| **M3** Dependências vulneráveis | Proporção de pacotes com pelo menos uma vulnerabilidade conhecida | npm audit + Trivy | Tendendo a 0% |
| **M4** Segredos expostos | Total de segredos nos *commits* dos PRs | Gitleaks | 0 |
| **M5** Alertas DAST | Alertas por nível de risco (*High*, *Medium*, *Low*, *Info*) | OWASP ZAP | 0 *High* |
| **M6** Alertas CodeQL | Achados de segurança *High*/*Critical* | CodeQL | 0 |
| **M7** Pontos de risco | Soma ponderada dos riscos não resolvidos (CVSS ou severidade convertida para 0 a 10) | Todas as ferramentas | Curva descendente |
| **M8** *Quality Gate Pass Rate* | Proporção de PRs aprovados pelo *Security Gate* | GitHub Actions | Tendência crescente |

## Métricas de processo (M9 a M12)

| Métrica | O que mede | Fonte | Esperado |
|---|---|---|---|
| **M9** *Cards* com AC de segurança | Proporção de *issues* fechadas com a *label* `security` | ZenHub / GitHub | Crescente |
| **M10** Densidade de ACs de segurança | Proporção dos ACs que vieram do SIG em relação ao total de ACs | *Cards* + registro do facilitador | Estável |
| **M11** Diferença de *Cycle Time* | Mediana do *Cycle Time* dos *cards* de segurança menos a dos demais | ZenHub (*In Progress* → fechamento) | Baixa e estável |
| **M12** Taxa de bloqueio de PRs | Proporção de PRs bloqueados pelo *Security Gate*, separando PRs de *cards* de segurança e os demais | GitHub Actions + vínculo PR → *issue* | Segurança ≤ demais |

As métricas M9 a M12 dependem da *label* `security` e da coluna *In Progress*. Como a equipe do estudo de caso não usou nenhuma das duas, elas também foram calculadas por uma **classificação do facilitador**: um *card* é de segurança quando tem pelo menos um AC vindo do SIG. Para a M11, foi usada também uma medida complementar, do primeiro *commit* do PR até o fechamento da *issue*.

## Regras de consolidação

Ao final de cada *release*, as métricas são consolidadas em uma planilha, seguindo estas regras:

- **Métricas de estado** (M1, M2, M3, M5, M6 e M7) usam a última execução do *pipeline* de cada repositório dentro da *release*.
- **Métricas de fluxo** (M4, M8, M9, M10, M11 e M12) contam os eventos que aconteceram dentro da *release*.
- Cada PR pertence à *release* da sua última execução do *pipeline*.
- Execuções canceladas não são consideradas.
- As datas são convertidas para o horário de Brasília (UTC-3).

## Como coletar

1. **Durante o estudo**, rode periodicamente os *scripts* de *backup*. Os artefatos do GitHub Actions expiram em 30 dias, e as *issues* podem ser alteradas pela equipe depois.
2. **A cada *sprint***, registre nos arquivos de [`scripts/manual/`](../scripts/manual/) o que não pode ser extraído automaticamente: os ACs que vieram do SIG em cada *card* (`ac_sig.csv`) e os PRs que não citam a *issue* (`vinculos.csv`). Fazer isso no fim do estudo é muito mais trabalhoso.
3. **Ao final de cada *release***, rode o `processar_metricas.py` para gerar a planilha.

O passo a passo completo está em [`scripts/README.md`](../scripts/README.md), e a planilha final do estudo está em [`resultados/`](../resultados/).

## Avaliação do SIG (T0 × T1)

O SIG é rotulado em dois momentos:

- **T0, ao final do Lean Inception:** registra as operacionalizações que já existem no projeto e marca com "!" as priorizadas. É a expectativa antes da codificação.
- **T1, ao final do estudo:** cada operacionalização é reavaliada com base no código, na documentação e nos alertas das ferramentas.

Em T1, cada operacionalização recebe um rótulo:

| Rótulo | Quando |
|---|---|
| **S** (*satisficed*) | Foi implementada e não há alertas de severidade alta abertos nos CWEs correspondentes |
| **W+** (*weakly satisficed*) | Foi implementada apenas em parte |
| **D** (*denied*) | Não foi implementada, ou foi implementada mas ainda há alertas de severidade alta abertos nos CWEs correspondentes |

Alertas de menor severidade não alteram o rótulo, assim como não bloqueiam o *Security Gate*. A ligação entre os alertas e o SIG é feita pelo CWE-ID de cada alerta, usando o [mapeamento CWE → SIG](../sig/mapeamento-cwe-sig.md). As operacionalizações sem CWE correspondente, como as de Disponibilidade, são avaliadas apenas pela implementação.

Os rótulos são propagados de baixo para cima pelas regras do NFR Framework:

- em uma ligação **AND**, o pai recebe o menor valor entre os filhos;
- em uma ligação **OR**, o pai recebe o maior valor entre os filhos;
- uma contribuição **`++`** (*MAKE*) repassa o valor do filho ao pai;
- uma contribuição **`+`** (*HELP*) repassa o valor do filho enfraquecido.

O resultado do estudo de caso está em [`sig/sig-situacao-atual.md`](../sig/sig-situacao-atual.md).

## Análise

A análise usa a técnica de **adequação ao padrão** (YIN, 2001): os valores observados são comparados com os esperados nas proposições do protocolo. Se coincidem, a proposição é reforçada; se divergem, investiga-se a causa. Além das curvas de cada métrica ao longo das *releases*, o protocolo prevê dois cruzamentos:

- **M10 × M1:** a *release* com mais ACs de segurança produziu código com melhor *Security Rating*?
- **M12 × M8:** a taxa de bloqueio caiu enquanto a taxa de aprovação subiu, um sinal de aprendizado da equipe?

Os detalhes estão na [Seção 9 do protocolo](../protocolo/protocolo-estudo-de-caso.md#9-análise).
