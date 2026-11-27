# 3. Scrum

Depois do Lean Inception, as funcionalidades do MVP vão para o *backlog* do produto e o desenvolvimento segue os ritos do Scrum (SCHWABER; SUTHERLAND, 2020). O SIG de segurança continua presente em dois pontos: na *Sprint Planning* e na escrita dos testes. A revisão de segurança na *Sprint Planning* foi inspirada no *backlog* de segurança proposto por Azham, Ghani e Ithnin (2011).

## 1. *Sprint Planning*

Para cada funcionalidade escolhida para a *sprint*, a equipe abre o [*checklist* do SIG](02-lean-inception.md#checklist-do-sig-de-segurança) e revisa as operacionalizações definidas no Lean Inception:

- **Manter:** a operacionalização continua fazendo sentido.
- **Ajustar:** a arquitetura mudou e a operacionalização precisa ser adaptada. Por exemplo, o controle de acesso passa a ser feito no BFF, e não no serviço.
- **Adicionar:** a funcionalidade, já detalhada, revelou um ponto de segurança que não tinha sido previsto.
- **Remover:** a operacionalização deixou de ser necessária.

O objetivo é que as restrições de segurança continuem coerentes com o que vai ser construído, antes de começar a codificação.

## 2. Escrever os critérios de aceitação de segurança

Cada operacionalização mantida vira um ou mais **critérios de aceitação (ACs) de segurança** no *card* da história de usuário, ao lado dos ACs funcionais. Os donos do produto validam o *card* completo.

Um AC de segurança descreve um **comportamento observável**, de forma que possa ser testado. Exemplo de recorte de uma história do estudo de caso: *"Como estudante, quero conquistar elos conforme acumulo XP, para acompanhar minha evolução, estabelecer novos objetivos e sentir que meu progresso na plataforma é reconhecido"*. Dos 13 cenários de aceitação da história, 5 eram de segurança:

| Cenário | Comportamento esperado | *Softgoal*: operacionalização do SIG |
|---|---|---|
| Consulta da própria progressão | O estudante autenticado visualiza seu XP, elo atual e histórico. | Autenticação: Senha |
| Perfil privado | O elo e os dados de um estudante com perfil privado não são exibidos no ranking para outros usuários. | Controle e consentimento do usuário: Mecanismos explícitos de *opt-in* e *opt-out* |
| Acesso indevido a dados privados de outro estudante | A consulta à progressão de um perfil privado, pela interface ou pela API, é negada e nenhum dado privado é retornado. | Controle de Acesso: RBAC; Verificação [Usuário]: Verificação *server-side* |
| Alteração indevida de XP ou elo | A tentativa de alterar diretamente o próprio XP ou elo, ou os de outro estudante, é negada e os dados permanecem inalterados. | Controle de Acesso: RBAC; Verificação [Usuário]: Verificação *server-side* |
| Configuração das faixas de XP | Um usuário sem permissão administrativa não consegue alterar as faixas de XP. | Controle de Acesso: RBAC |

*Fonte: adaptado de AnatoQuizUp (2026), [issue #82](https://github.com/fga-eps-mds/2026-2-AnatoQuizUp-Doc/issues/82).*

**Recomendação:** indique no próprio AC qual operacionalização do SIG o originou, por exemplo com um sufixo `(SIG: Controle de Acesso → RBAC)`. No estudo de caso, a escrita dos critérios não era padronizada, e a contagem de ACs de segurança (métrica M10) teve de ser feita à mão, *card* a *card*.

## 3. Marcar o *card*

- Adicione a ***label* `security`** a todo *card* que tenha pelo menos um AC de segurança. A *label* é o que permite comparar *cards* de segurança com os demais nas métricas M9, M11 e M12.
- **Vincule cada *pull request* à sua *issue***, por exemplo com `Closes #82` na descrição do PR. Sem esse vínculo, o resultado do *pipeline* não pode ser associado ao *card*.

## 4. Testes

Os testes são escritos pelos próprios desenvolvedores, usando os ACs de segurança e o SIG como direcionamento. Como cada AC descreve um comportamento esperado, cada um deve gerar pelo menos um caso de teste. Por exemplo, o cenário "Acesso indevido a dados privados de outro estudante" vira um teste que faz a requisição à API com o *token* de outro usuário e verifica que a resposta é negada e não contém dados privados.

## 5. Durante a *sprint*

- **Mova o *card* para *In Progress*** quando o trabalho começar. O *Cycle Time* (métrica M11) é medido da entrada nessa coluna até o fechamento.
- **Corrija o que o *pipeline* apontar** antes de integrar. A *branch* `main` só aceita PRs aprovados pelo *Security Gate* ([04-pipelines.md](04-pipelines.md)).

## 6. Revisão pelo facilitador

Ao longo das *sprints*, o facilitador de segurança:

1. Revisa os *cards* e aponta ACs de segurança que faltam e *labels* `security` ausentes.
2. Registra quantos ACs de cada *card* vieram do SIG (arquivo [`scripts/manual/ac_sig.csv`](../scripts/manual/ac_sig.csv)).
3. Verifica no código e na documentação se os ACs foram de fato implementados, para atualizar a propagação no SIG.

No fim do ciclo, o SIG é rotulado no estado **T1** e comparado com o T0 ([05-coleta-e-metricas.md](05-coleta-e-metricas.md#avaliação-do-sig-t0--t1)).
