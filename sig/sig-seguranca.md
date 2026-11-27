# SIG de Segurança

*Softgoal Interdependency Graph* (SIG) de segurança, construído com o NFR Framework. É o modelo base, sem rótulos de avaliação, usado como ferramenta de apoio na Lean Inception e nas *Sprint Plannings*. Cada operacionalização priorizada entra no ZenHub como critério de aceitação de um *card* funcional, com a *label* `security`.

![SIG de Segurança](sig-seguranca.png)

## Legenda

| Elemento | Significado |
|---|---|
| Nuvem de contorno fino | *Softgoal* de segurança |
| Nuvem de contorno grosso | Operacionalização |
| `AND` | Decomposição: o pai só é atendido se todos os filhos forem atendidos |
| `OR` | Decomposição: basta um dos filhos para atender o pai |
| `++` / `+` | Contribuição *make* / *help* da operacionalização (ou do *softgoal*) para o pai |

## Estrutura

Os itens em **negrito** são *softgoals*; os demais são operacionalizações. Entre colchetes está o tipo de ligação com o pai.

- **Segurança**
  - **Disponibilidade** [AND]
    - **Continuidade de operações** [AND]
      - Planos de Continuidade de Operações [++]
    - **Recuperabilidade de desastres** [AND]
      - Backup [+]
      - Testes Periódicos de Restauração [+]
  - **Integridade** [AND]
    - **Completude** [AND]
      - Tratamento seguro de erro [++]
    - **Acurácia** [AND]
      - **Acurácia [Usuário]** [AND]
        - **Validação [Usuário]** [+]
          - Allowlist [++]
          - Bounds Checking [+]
        - **Verificação [Usuário]** [+]
          - Server Side [+]
      - **Acurácia [Dados]** [AND]
        - **Validação [Dados]** [+]
          - Server Side [+]
          - Consultas Parametrizadas [+]
        - **Verificação [Dados]** [+]
          - Teste Fuzzy [++]
  - **Confidencialidade** [AND]
    - **Criptografia** [+]
      - **Criptografia de armazenamento** [AND]
        - Cifragem simétrica [++]
        - Cifragem assimétrica [+]
      - **Criptografia de comunicação** [AND]
        - TLS [++]
    - **Privacidade** [+]
      - **Avaliação e minimização de dados** [+]
        - Avaliação de impacto à proteção dos dados [+]
        - Não armazenar dados [muito sensíveis] em longo prazo [+]
      - **Controle e consentimento do usuário** [+]
        - Rotinas de deleção de dados [+]
        - Mecanismos explícitos de opt-in/opt-out [+]
    - **Controle de Acesso** [++]
      - MAC [OR]
      - DAC [OR]
      - ABAC [OR]
      - RBAC [OR]
  - **Autenticidade** [AND]
    - **Controle de Acesso** [AND] *(mesmo nó de Confidencialidade)*
    - **Autenticação** [AND] *(também contribui [+] para Controle de Acesso)*
      - Biometria [OR]
      - Senha [OR]
      - MultiFator [OR]
      - T-MFA [OR]
      - AS-MFA [OR]
    - **Verificação de identidade** [AND]
      - Assinaturas Digitais Criptográficas (ECC) [++]
    - **Segurança de Credenciais** [AND]
      - Armazenamento com hash [OR]
      - Protocolo TOPRF [OR]
      - Biometria local sem transmissão [OR]
    - **Políticas de Credenciais** [AND]
      - Filtro de Senhas [++]
  - **Não repúdio** [AND]
    - **Não repúdio de origem** [AND]
      - Assinaturas Digitais Criptográficas (ECC) [++]
    - **Não repúdio de recepção** [AND]
      - Confirmação de recebimento [++]
    - **Auditabilidade e Resolução de Disputas** [AND]
      - Trilha de auditabilidade [++]

O mapeamento entre os *softgoals* e os identificadores CWE está em [mapeamento-cwe-sig.md](mapeamento-cwe-sig.md). A avaliação do grafo ao final do estudo está em [sig-situacao-atual.md](sig-situacao-atual.md).
