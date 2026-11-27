# Mapeamento entre CWE e SIG de Segurança

A conexão entre os alertas das ferramentas e o [SIG de Segurança](sig-seguranca.md) é feita pelo CWE-ID, conforme descrito no [protocolo](../protocolo/protocolo-estudo-de-caso.md#78-nfr-framework). Para isso, foi construído um mapeamento que relaciona cada operacionalização do SIG às CWEs que ela previne, apresentado por pilar nas Tabelas 1 a 5. As CWEs foram selecionadas a partir das 25 fraquezas mais perigosas de 2025 listadas pela MITRE (2025) e de outras fraquezas relacionadas às operacionalizações do SIG (MITRE, 2026).

As operacionalizações sem CWE correspondente, como as de Disponibilidade e a Confirmação de recebimento, são avaliadas em T1 apenas pela sua implementação nos critérios de aceitação.

## Tabela 1 — Disponibilidade

| *Softgoal* | Operacionalização | CWE |
|---|---|---|
| Continuidade de Operações | Planos de Continuidade de Operações | Sem CWE correspondente |
| Recuperabilidade de Desastres | *Backup* | Sem CWE correspondente |
| Recuperabilidade de Desastres | Testes de Restauração | Sem CWE correspondente |

*Fonte: Autor.*

## Tabela 2 — Integridade

| *Softgoal* | Operacionalização | CWE |
|---|---|---|
| Completude | Tratamento seguro de erro | CWE-200, CWE-209 |
| Validação [Usuário] | *Allow list* | CWE-20, CWE-77, CWE-78, CWE-79, CWE-94, CWE-434 |
| Validação [Usuário] | *Bounds Checking* | CWE-20, CWE-120, CWE-121, CWE-122, CWE-125, CWE-787 |
| Verificação [Usuário] | Verificação *Server-side* | CWE-77, CWE-78, CWE-79, CWE-94, CWE-352, CWE-434, CWE-602, CWE-918 |
| Validação [Dados] | *Server-side* | CWE-602 |
| Validação [Dados] | Consultas Parametrizadas | CWE-89 |
| Verificação [Dados] | Testes de *Fuzzing* | CWE-20 |

*Fonte: Autor, com base em MITRE (2025) e MITRE (2026).*

## Tabela 3 — Confidencialidade

| *Softgoal* | Operacionalização | CWE |
|---|---|---|
| Criptografia de armazenamento | Cifragem simétrica | CWE-311, CWE-327 |
| Criptografia de armazenamento | Cifragem assimétrica | CWE-311, CWE-327 |
| Criptografia de comunicação | TLS | CWE-319 |
| Avaliação e minimização dos dados | Avaliação do impacto de proteção | CWE-359 |
| Avaliação e minimização dos dados | Não armazenamento de dados a longo prazo | CWE-359 |
| Controle e consentimento do usuário | Rotinas de exclusão de dados | Sem CWE correspondente |
| Controle e consentimento do usuário | Mecanismos explícitos de *opt-in* e *opt-out* | CWE-359 |

*Fonte: Autor, com base em MITRE (2026).*

## Tabela 4 — Autenticidade

| *Softgoal* | Operacionalização | CWE |
|---|---|---|
| Controle de Acesso | RBAC | CWE-200, CWE-284, CWE-639, CWE-862, CWE-863 |
| Controle de Acesso | DAC | CWE-200, CWE-284, CWE-639, CWE-862, CWE-863 |
| Controle de Acesso | ABAC | CWE-200, CWE-284, CWE-639, CWE-862, CWE-863 |
| Controle de Acesso | MAC | CWE-200, CWE-284, CWE-639, CWE-862, CWE-863 |
| Autenticação | Multifator | CWE-306, CWE-308 |
| Autenticação | Biometria | CWE-306 |
| Autenticação | Senha | CWE-306 |
| Autenticação | T-MFA | CWE-306, CWE-308 |
| Autenticação | AS-MFA | CWE-306, CWE-308 |
| Verificação de identidade | Assinaturas digitais criptografadas (ECC) | CWE-347 |
| Segurança de Credenciais | Armazenamento de senha com *hash* | CWE-256, CWE-916 |
| Segurança de Credenciais | Protocolo TOPRF | CWE-256, CWE-916 |
| Segurança de Credenciais | Biometria protegida localmente | Sem CWE correspondente |
| Políticas de Credenciais | Filtro de senha | CWE-521 |

*Fonte: Autor, com base em MITRE (2025) e MITRE (2026).*

## Tabela 5 — Não repúdio

| *Softgoal* | Operacionalização | CWE |
|---|---|---|
| Não repúdio de origem | Assinatura digital criptografada | CWE-347 |
| Não repúdio de recepção | Confirmação de recebimento | Sem CWE correspondente |
| Auditabilidade e resolução de disputas | Trilha de auditoria | CWE-778 |

*Fonte: Autor, com base em MITRE (2026).*

---

## Referências

MITRE. **2025 CWE Top 25 Most Dangerous Software Weaknesses**. 2025. Disponível em: <https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html>. Acesso em: 26 out. 2026.

MITRE. **CWE List Version 4.X: Common Weakness Enumeration**. 2026. Disponível em: <https://cwe.mitre.org/data/index.html>. Acesso em: 26 out. 2026.
