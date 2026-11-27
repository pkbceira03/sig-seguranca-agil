# 2. Lean Inception

O Lean Inception é um *workshop* de uma semana para alinhar a equipe e definir o MVP do produto (CAROLI, 2018). A agenda tem atividades de *brainstorm*, revisão e sequenciamento de funcionalidades, mas nenhuma voltada aos requisitos não funcionais. Este guia mostra onde e como o SIG de segurança entra nesse *workshop*.

## Onde o SIG entra

O SIG é usado na atividade de **detalhamento de funcionalidades**, em que cada funcionalidade é dividida em tarefas menores para, em seguida, calcular esforço, tempo e custo.

```
Brainstorm de funcionalidades → Revisão de funcionalidades → Sequenciador
→ Detalhamento de funcionalidades  ◀── SIG de segurança
→ Cálculo de esforço, tempo e custo
```

Essa atividade foi escolhida por dois motivos:

- É o momento em que a funcionalidade é decomposta, então as tarefas de segurança aparecem junto com as funcionais.
- O cálculo de esforço, tempo e custo, que vem logo depois, já passa a considerar a segurança, e as estimativas do MVP ficam mais realistas.

## Antes do *workshop*

O facilitador de segurança deve:

1. **Apresentar o SIG à equipe** em uma reunião própria, antes do Lean Inception. Explique os cinco pilares, a diferença entre *softgoal* e operacionalização e o significado das ligações (AND, OR, `++`, `+`). O grafo completo está em [`sig/sig-seguranca.md`](../sig/sig-seguranca.md).
2. **Entregar o [*checklist* do SIG](#checklist-do-sig-de-segurança)**, que é a versão em lista do grafo e foi o formato mais fácil para a equipe consultar durante as atividades.
3. **Marcar o que já existe no projeto**, se o produto já estiver em andamento. No estudo de caso, a equipe deu continuidade a um projeto existente, e várias operacionalizações (RBAC, senha com *hash*, consultas parametrizadas, verificação *server-side* etc.) já estavam implementadas. Essas operacionalizações devem ser mantidas e não precisam ser planejadas de novo.

## Passo a passo

### 1. Selecionar operacionalizações por funcionalidade

Para cada funcionalidade do MVP, a equipe percorre os cinco pilares do *checklist* e pergunta: **"essa funcionalidade toca em algo que este *softgoal* protege?"**. Por exemplo, uma funcionalidade de ranking com perfis privados toca em Controle de Acesso (quem pode ver o quê) e em Controle e consentimento do usuário (o usuário escolhe se aparece).

Ao escolher, respeite o tipo de ligação do SIG:

- **AND:** todos os filhos precisam ser feitos para satisfazer o pai. Por exemplo, Criptografia exige criptografia de armazenamento **e** de comunicação.
- **OR:** basta um dos filhos. Por exemplo, para Controle de Acesso, basta adotar RBAC, **ou** DAC, **ou** ABAC, **ou** MAC.

### 2. Priorizar

Com o facilitador, a equipe marca com **"!"** as operacionalizações prioritárias para o MVP, seguindo a notação de priorização do NFR Framework. Elas são as que precisam ser implementadas ou mantidas durante o desenvolvimento.

O estado do SIG ao fim desta etapa, com o que já existe e o que foi priorizado, é o **T0**. Ele é a expectativa contra a qual o resultado final (T1) será comparado ([05-coleta-e-metricas.md](05-coleta-e-metricas.md#avaliação-do-sig-t0--t1)).

### 3. Operacionalizações sem funcionalidade

Algumas operacionalizações não pertencem a nenhuma funcionalidade específica. São, em geral, de infraestrutura ou de processo:

- Planos de Continuidade de Operações;
- *Backup* e Testes Periódicos de Restauração;
- Trilha de auditabilidade, quando for transversal ao sistema.

No estudo de caso, essas operacionalizações foram priorizadas, mas, como nunca viraram critério de aceitação de um *card*, não foram implementadas. **Crie para cada uma delas um item técnico próprio no *backlog***, com responsável e critério de pronto, em vez de esperar que apareçam dentro de uma história de usuário.

### 4. Incluir no cálculo de esforço

As operacionalizações selecionadas viram tarefas da funcionalidade e entram no dimensionamento (pequena, média, grande) e na estimativa de tempo das ondas do sequenciador, junto com as tarefas funcionais.

## Saídas da etapa

- Lista de operacionalizações de segurança por funcionalidade do MVP.
- SIG marcado no estado **T0**: o que já existe e o que foi priorizado com "!".
- *Backlog* do produto com as histórias de usuário e os itens técnicos de segurança.
- Estimativas de esforço, tempo e custo que já consideram a segurança.

---

## *Checklist* do SIG de segurança

Versão em lista do [SIG de segurança](../sig/sig-seguranca.md), para usar no Lean Inception e nas *Sprint Plannings*. Copie para a documentação do projeto e marque com `[x]` o que já existe ou foi implementado.

**Legenda:**

- `[AND]`: todas as ramificações filhas são obrigatórias para atingir o objetivo pai.
- `[OR]`: basta realizar uma das opções para atingir o objetivo.
- `[++]`: contribuição do tipo *MAKE*, que atende plenamente ao requisito.
- `[+]`: contribuição do tipo *HELP*, que ajuda parcialmente a atender ao requisito.

```markdown
- [ ] **1. Autenticidade** [AND]
  - [ ] **Controle de Acesso** [OR]
    - [ ] MAC (Mandatory Access Control)
    - [ ] DAC (Discretionary Access Control)
    - [ ] ABAC (Attribute-Based Access Control)
    - [ ] RBAC (Role-Based Access Control)
  - [ ] **Autenticação** [OR]
    - [ ] Biometria
    - [ ] Senha
    - [ ] MultiFator (MFA)
    - [ ] T-MFA
    - [ ] AS-MFA
  - [ ] **Verificação de Identidade**
    - [ ] Assinaturas Digitais Criptográficas (ECC) [++]
  - [ ] **Segurança de Credenciais** [OR]
    - [ ] Armazenamento com hash
    - [ ] Biometria local sem transmissão
    - [ ] Protocolo TOPRF
  - [ ] **Políticas de Credenciais**
    - [ ] Filtro de senhas fracas / vazadas [++]

- [ ] **2. Confidencialidade** [AND]
  - [ ] **Criptografia** [AND]
    - [ ] Criptografia de Armazenamento [OR]
      - [ ] Cifragem simétrica
      - [ ] Cifragem assimétrica
    - [ ] Criptografia de Comunicação
      - [ ] TLS [++]
  - [ ] **Privacidade** [AND]
    - [ ] Avaliação e Minimização de Dados [OR]
      - [ ] Avaliação de impacto à proteção dos dados (RIPD)
      - [ ] Não armazenar dados [muito sensíveis] em longo prazo
    - [ ] Controle e Consentimento do Usuário [OR]
      - [ ] Rotinas de deleção de dados
      - [ ] Mecanismos explícitos de opt-in / opt-out

- [ ] **3. Disponibilidade** [AND]
  - [ ] **Continuidade de Operações**
    - [ ] Planos de Continuidade de Operações [++]
  - [ ] **Recuperabilidade de Desastres**
    - [ ] Backup [+]
    - [ ] Testes Periódicos de Restauração [+]

- [ ] **4. Integridade** [AND]
  - [ ] **Completude**
    - [ ] Tratamento seguro de erro [++]
  - [ ] **Acurácia [Usuário]** [AND]
    - [ ] Validação [Usuário]
      - [ ] Allowlist [++]
      - [ ] Bounds Checking [+]
    - [ ] Verificação [Usuário]
      - [ ] Verificação no lado do servidor (server-side) [++]
  - [ ] **Acurácia [Dados]** [AND]
    - [ ] Validação [Dados]
      - [ ] Consultas Parametrizadas [++]
      - [ ] Verificação no lado do servidor (server-side) [++]
    - [ ] Verificação [Dados]
      - [ ] Testes de Fuzzing [+]

- [ ] **5. Não repúdio** [AND]
  - [ ] **Não repúdio de Origem**
    - [ ] Assinatura digital criptográfica [++]
  - [ ] **Não repúdio de Recepção**
    - [ ] Confirmação de recebimento [++]
  - [ ] **Auditabilidade e Resolução de Disputas**
    - [ ] Trilha de auditabilidade [++]
```
