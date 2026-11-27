# 1. Visão Geral

Este playbook descreve como integrar requisitos de segurança ao ciclo de vida ágil, da concepção do produto até a construção do MVP, usando um **SIG (*Softgoal Interdependency Graph*) de segurança** construído com o NFR Framework. É a abordagem proposta e avaliada no TCC *Segurança no Ciclo de Vida Ágil, uma Abordagem de Modelagem Qualitativa da Concepção à Construção de um MVP Seguro*.

## O problema

Requisitos de segurança costumam ser deixados para o fim do desenvolvimento, quando incorporá-los é mais difícil e mais caro. As metodologias ágeis não resolvem isso sozinhas: elas oferecem poucos artefatos para os requisitos não funcionais, e a agenda do Lean Inception, por exemplo, só tem atividades voltadas aos requisitos funcionais que formam o MVP.

## A abordagem

O SIG de segurança funciona como um catálogo já pronto de objetivos e operacionalizações de segurança, organizado em cinco pilares: Disponibilidade, Integridade, Confidencialidade, Autenticidade e Não repúdio. Ele entra no processo em três momentos:

| Momento | Cerimônia | O que acontece | Guia |
|---|---|---|---|
| 1 | Lean Inception: detalhamento de funcionalidades | A equipe escolhe e prioriza, para cada funcionalidade, as operacionalizações do SIG. O esforço de segurança já entra no cálculo de esforço, tempo e custo do MVP | [02-lean-inception.md](02-lean-inception.md) |
| 2 | Scrum: *Sprint Planning* | As operacionalizações das funcionalidades da *sprint* são revisadas e viram critérios de aceitação (ACs) de segurança nos *cards*, com a *label* `security` | [03-scrum.md](03-scrum.md) |
| 3 | Scrum: desenvolvimento e testes | Os ACs de segurança orientam a escrita dos testes | [03-scrum.md](03-scrum.md#4-testes) |

Em paralelo, um ***pipeline* de verificação** roda a cada *pull request* e bloqueia a integração quando encontra problemas graves de segurança ([04-pipelines.md](04-pipelines.md)). Os dados desse *pipeline* e do quadro da equipe alimentam as métricas que avaliam o efeito da abordagem ([05-coleta-e-metricas.md](05-coleta-e-metricas.md)).

## Papéis

| Papel | Responsabilidades |
|---|---|
| **Equipe de desenvolvimento** | Seleciona as operacionalizações do SIG no Lean Inception, escreve os ACs de segurança e a *label* `security` nos *cards*, implementa, escreve os testes e corrige o que o *pipeline* apontar |
| **Donos do produto** | Validam os *cards* e os seus critérios de aceitação, incluindo os de segurança |
| **Facilitador de segurança** | Conduz o uso do SIG no Lean Inception, orienta as primeiras *Sprint Plannings*, mantém os *pipelines*, revisa os *cards*, coleta as métricas e rotula o SIG no início (T0) e no fim (T1). No estudo de caso, esse papel foi exercido pelo pesquisador, que não codificava nem fazia *code review* |

## Artefatos

| Artefato | Onde está |
|---|---|
| SIG de segurança (grafo e descrição) | [`sig/sig-seguranca.md`](../sig/sig-seguranca.md) |
| *Checklist* do SIG para uso nas cerimônias | [02-lean-inception.md](02-lean-inception.md#checklist-do-sig-de-segurança) |
| Mapeamento entre CWE e operacionalizações | [`sig/mapeamento-cwe-sig.md`](../sig/mapeamento-cwe-sig.md) |
| *Pipelines* de verificação | [`pipelines/`](../pipelines/) |
| *Scripts* de coleta e cálculo das métricas | [`scripts/`](../scripts/) |
| Protocolo do estudo de caso | [`protocolo/protocolo-estudo-de-caso.md`](../protocolo/protocolo-estudo-de-caso.md) |

## Pré-requisitos

- Repositórios no **GitHub**, com GitHub Actions habilitado.
- Um quadro de tarefas com uma coluna de "em andamento", como o **ZenHub**, para medir o *Cycle Time*.
- Um projeto no **SonarCloud** para cada repositório.
- Os *pipelines* foram escritos para projetos **Node.js/TypeScript**. Para outras linguagens, é preciso trocar as etapas de instalação, de testes e o npm audit.

## Pontos de atenção do estudo de caso

A abordagem foi aplicada em uma equipe da disciplina de Engenharia de Produto de Software da UnB, ao longo de duas *releases*. O produto atendeu às expectativas de segurança, mas a aplicação mostrou pontos que uma nova equipe deve tratar desde o início:

1. **Operacionalizações que não cabem em uma funcionalidade ficam para trás.** *Backup*, planos de continuidade de operações e testes de restauração não viraram critério de aceitação de nenhum *card* e não foram implementados. Crie *cards* técnicos próprios para elas (ver [02-lean-inception.md](02-lean-inception.md#3-operacionalizações-sem-funcionalidade)).
2. **A *label* `security` não foi adotada pela equipe**, mesmo com lembretes. Combine com a equipe que um *card* só entra na *sprint* com a *label* quando tiver AC de segurança, e revise isso na *Sprint Planning*.
3. **A coluna *In Progress* quase não foi usada**, o que deixou a maioria dos *cards* sem *Cycle Time*. Combine que todo *card* passa por essa coluna.
4. **O facilitador precisa estar nas *Sprint Plannings*.** No estudo, as datas não foram repassadas e a revisão só pôde ser feita depois, nos *cards*. Agende as cerimônias com o facilitador no primeiro dia.
5. **Confira a configuração do SonarCloud no primeiro *pull request*.** A chave do projeto estava desatualizada e a primeira *release* ficou quase sem análises, que precisaram ser refeitas depois.
6. **Os *cards* de segurança levam mais tempo.** Na segunda *release*, eles levaram de 2 a 5 dias a mais e foram bloqueados pelo *pipeline* com mais frequência que os demais. Considere esse esforço no planejamento das *sprints*.
