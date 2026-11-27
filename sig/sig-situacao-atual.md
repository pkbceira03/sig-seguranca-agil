# SIG — Situação Atual (T0 × T1)

O SIG de segurança foi rotulado em dois momentos, conforme a Seção 7.8 do [protocolo](../protocolo/protocolo-estudo-de-caso.md#78-nfr-framework):

- **T0 (pós-Lean Inception):** estado das operacionalizações já existentes no projeto e marcação com "!" das operacionalizações priorizadas com a equipe. É a expectativa antes da codificação.
- **T1 (pós-fase de testes):** reavaliação de cada operacionalização com base no código, na documentação e nas evidências das ferramentas (via [mapeamento CWE](mapeamento-cwe-sig.md)), com propagação dos rótulos até os *softgoals* de nível superior.

O grafo base, sem rótulos, está em [sig-seguranca.md](sig-seguranca.md).

## Legenda

| Rótulo | Significado |
|---|---|
| **S** | *Satisficed*: implementada e sem alertas de severidade alta abertos nos CWEs correspondentes |
| **W+** | *Weakly satisficed*: implementada apenas em parte |
| **D** | *Denied*: não implementada, ou implementada com alertas de severidade alta abertos nos CWEs correspondentes |
| — | Sem rótulo: em T0, não existia no projeto; em T1, alternativa não adotada |
| **!** | Operacionalização priorizada com a equipe na Lean Inception |

## T0 — Pós-Lean Inception

![SIG de Segurança — T0](sig-t0.png)

## T1 — Pós-fase de testes

![SIG de Segurança — T1](sig-t1.png)

## Comparação das operacionalizações priorizadas (!)

| Operacionalização | Softgoal atendido | T0 | T1 |
|---|---|:-:|:-:|
| Planos de Continuidade de Operações | Continuidade de operações | — | D |
| Backup | Recuperabilidade de desastres | — | D |
| Testes Periódicos de Restauração | Recuperabilidade de desastres | — | D |
| Tratamento seguro de erro | Completude | S | S |
| Allowlist | Validação [Usuário] | S | S |
| Bounds Checking | Validação [Usuário] | S | S |
| Server Side | Verificação [Usuário] / Validação [Dados] | S | S |
| Consultas Parametrizadas | Validação [Dados] | S | S |
| Teste Fuzzy | Verificação [Dados] | — | D |
| Cifragem simétrica | Criptografia de armazenamento | — | D |
| Cifragem assimétrica | Criptografia de armazenamento | — | D |
| TLS | Criptografia de comunicação | — | **W+** |
| Não armazenar dados [muito sensíveis] em longo prazo | Avaliação e minimização de dados | W+ | W+ |
| Rotinas de deleção de dados | Controle e consentimento do usuário | — | D |
| Mecanismos explícitos de opt-in/opt-out | Controle e consentimento do usuário | W+ | W+ |
| RBAC | Controle de Acesso | S | S |
| Senha | Autenticação | S | S |
| Assinaturas Digitais Criptográficas (ECC) | Verificação de identidade | — | D |
| Armazenamento com hash | Segurança de Credenciais | S | S |
| Filtro de Senhas | Políticas de Credenciais | W+ | W+ |
| Assinaturas Digitais Criptográficas (ECC) | Não repúdio de origem | — | D |
| Confirmação de recebimento | Não repúdio de recepção | — | D |
| Trilha de auditabilidade | Auditabilidade e Resolução de Disputas | — | **W+** |

| | S | W+ | D | Sem rótulo |
|---|:-:|:-:|:-:|:-:|
| **T0** | 8 | 3 | 0 | 12 |
| **T1** | 8 | 5 | 10 | 0 |

As 11 operacionalizações que já existiam em T0 mantiveram o rótulo em T1. Das 12 que não existiam, 2 foram implementadas em parte (TLS e Trilha de auditabilidade) e 10 ficaram *denied*.

Fora das priorizadas, *Avaliação de impacto à proteção dos dados* passou de — para W+. Não foram adotadas em nenhum momento: MAC, DAC e ABAC (Controle de Acesso); Biometria, MultiFator, T-MFA e AS-MFA (Autenticação); Protocolo TOPRF e Biometria local sem transmissão (Segurança de Credenciais).

## Comparação dos softgoals

| Softgoal | Pai | T0 | T1 |
|---|---|:-:|:-:|
| **Segurança** | — | — | **D** |
| Disponibilidade | Segurança | — | D |
| Continuidade de operações | Disponibilidade | — | D |
| Recuperabilidade de desastres | Disponibilidade | — | D |
| Integridade | Segurança | W+ | W+ |
| Completude | Integridade | S | S |
| Acurácia | Integridade | W+ | W+ |
| Acurácia [Usuário] | Acurácia | S | S |
| Validação [Usuário] | Acurácia [Usuário] | S | S |
| Verificação [Usuário] | Acurácia [Usuário] | S | S |
| Acurácia [Dados] | Acurácia | W+ | W+ |
| Validação [Dados] | Acurácia [Dados] | S | S |
| Verificação [Dados] | Acurácia [Dados] | — | D |
| Confidencialidade | Segurança | W+ | W+ |
| Criptografia | Confidencialidade | — | D |
| Criptografia de armazenamento | Criptografia | — | D |
| Criptografia de comunicação | Criptografia | — | W+ |
| Privacidade | Confidencialidade | W+ | W+ |
| Avaliação e minimização de dados | Privacidade | W+ | W+ |
| Controle e consentimento do usuário | Privacidade | W+ | W+ |
| Controle de Acesso | Confidencialidade / Autenticidade | S | S |
| Autenticidade | Segurança | — | D |
| Autenticação | Autenticidade | S | S |
| Verificação de identidade | Autenticidade | — | D |
| Segurança de Credenciais | Autenticidade | S | S |
| Políticas de Credenciais | Autenticidade | W+ | W+ |
| Não repúdio | Segurança | — | D |
| Não repúdio de origem | Não repúdio | — | D |
| Não repúdio de recepção | Não repúdio | — | D |
| Auditabilidade e Resolução de Disputas | Não repúdio | — | W+ |
