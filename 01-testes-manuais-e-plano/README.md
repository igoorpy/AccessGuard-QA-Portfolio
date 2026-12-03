# Plano de Testes e Modelagem de Cenários — AccessGuard

Documentação da estratégia de testes funcionais e de segurança aplicada ao **AccessGuard (IAM)**, cobrindo análise de riscos, modelagem de regras de negócio (Tabela de Decisão RBAC, Transição de Estados e Análise de Valor Limite) e casos de teste manuais.

---

## 1. Análise de Riscos do Produto

| ID | Área / Funcionalidade | Risco Identificado | Probabilidade | Impacto | Mitigação / Foco de Teste |
|----|-----------------------|--------------------|:-------------:|:-------:|---------------------------|
| **RSK-01** | Controle de Acesso (RBAC) | Usuário `COLABORADOR` ou `AUDITOR` acessar rotas administrativas (`/admin/usuarios` ou `/api/admin/**`) via URL direta ou token JWT. | Média | Crítico | Validar bloqueio HTTP `403 Forbidden` em todas as rotas Web e endpoints REST para perfis sem permissão. |
| **RSK-02** | Proteção contra Força Bruta | Conta não ser bloqueada após atingir o limite de 3 falhas consecutivas ou permitir login mesmo estando com status `BLOQUEADO`. | Média | Alto | Testar limites exatos (2, 3 e 4 tentativas) e validar bloqueio imediato na 3ª falha. |
| **RSK-03** | Trilha de Auditoria | Ações críticas (login, bloqueio, desbloqueio, troca de senha/perfil) não serem registradas ou gravarem eventos duplicados. | Alta | Alto | Conferir unicidade e integridade dos registros na tabela/tela `/auditoria` após cada ação. |
| **RSK-04** | Proteção CSRF & Sessão | Formulários Web (como `/logout` ou edição de usuário) falharem por ausência de token CSRF ou manterem sessão ativa após logout. | Média | Alto | Validar envio de `_csrf` e redirecionamento para `/login` ao tentar voltar após logout. |

---

## 2. Modelagem de Testes (Caixa-Preta)

### 2.1. Tabela de Decisão — Permissões RBAC

| Condições / Ações | Regra 1 (`ADMIN`) | Regra 2 (`AUDITOR`) | Regra 3 (`COLABORADOR`) | Regra 4 (Não Autenticado) |
|-------------------|:-----------------:|:-------------------:|:-----------------------:|:-------------------------:|
| **Autenticado?** | Sim | Sim | Sim | Não |
| **Papel do Usuário** | `ADMIN` | `AUDITOR` | `COLABORADOR` | N/A |
| Acessar `/dashboard` e `/perfil` | Permitido (`200`) | Permitido (`200`) | Permitido (`200`) | Redireciona `/login` (`302`) |
| Acessar `/auditoria` e `GET /api/auditoria` | Permitido (`200`) | Permitido (`200`) | Negado (`403`) | Redireciona `/login` (`302` / `401`) |
| Acessar `/admin/usuarios` e `/api/admin/**` | Permitido (`200`) | Negado (`403`) | Negado (`403`) | Redireciona `/login` (`302` / `401`) |

### 2.2. Transição de Estados e Análise de Valor Limite (Força Bruta)

Regra de negócio: o contador `tentativas_falha` inicia em `0`. Ao atingir **3 falhas consecutivas**, o status transita de `ATIVO` para `BLOQUEADO`. Um login bem-sucedido antes do bloqueio zera o contador para `0`.

| Estado Atual | Evento / Entrada (Valor Limite) | Tentativas Antes | Tentativas Depois | Próximo Estado | Evento Auditado |
|--------------|----------------------------------|:----------------:|:-----------------:|:--------------:|-----------------|
| `ATIVO` | Senha incorreta (1ª falha) | `0` | `1` | `ATIVO` | `LOGIN_FALHA` |
| `ATIVO` | Senha incorreta (2ª falha — limite inferior) | `1` | `2` | `ATIVO` | `LOGIN_FALHA` |
| `ATIVO` | Senha válida antes do bloqueio | `2` | `0` | `ATIVO` | `LOGIN_SUCESSO` |
| `ATIVO` | Senha incorreta (3ª falha — limite exato) | `2` | `3` | `BLOQUEADO` | `CONTA_BLOQUEADA` |
| `BLOQUEADO` | Tentativa de login (mesmo com senha correta) | `3` | `3` | `BLOQUEADO` | `LOGIN_FALHA` |
| `BLOQUEADO` | Desbloqueio por usuário `ADMIN` | `3` | `0` | `ATIVO` | `CONTA_DESBLOQUEADA` |

---

## 3. Matriz de Casos de Teste Manuais

| ID | Módulo | Cenário / Objetivo | Pré-condição | Passos de Execução | Resultado Esperado | Status |
|----|--------|--------------------|--------------|--------------------|--------------------|:------:|
| **CT-MAN-001** | Autenticação | Login bem-sucedido com perfil `ADMIN` | Usuário `admin@accessguard.com` ativo | 1. Acessar `/login`<br>2. Informar e-mail e senha válidos<br>3. Clicar em **Entrar** | Redireciona para `/dashboard`, exibe badge `ADMIN` e menus completos na sidebar. | PASSED |
| **CT-MAN-002** | Autenticação | Rejeição de credenciais inválidas | Usuário ativo existente | 1. Acessar `/login`<br>2. Informar senha incorreta<br>3. Clicar em **Entrar** | Permanece em `/login`, exibe alerta de credenciais inválidas e incrementa `tentativas_falha` para `1`. | PASSED |
| **CT-MAN-003** | Segurança | Bloqueio automático após 3 tentativas falhas | Conta ativa com `0` falhas | 1. Errar a senha 3 vezes seguidas no `/login` | Na 3ª tentativa exibe *"Conta bloqueada. Contate o administrador."* e altera status para `BLOQUEADO`. | PASSED |
| **CT-MAN-004** | Segurança | Impedir acesso de conta bloqueada mesmo com senha correta | Conta com status `BLOQUEADO` | 1. Tentar logar informando a senha correta da conta bloqueada | Acesso negado com mensagem de conta bloqueada. | PASSED |
| **CT-MAN-005** | Gestão Admin | Criação de novo usuário pelo `ADMIN` | Logado como `ADMIN` | 1. Acessar `/admin/usuarios`<br>2. Clicar em **Novo Usuário**<br>3. Preencher nome, e-mail, senha e papel `COLABORADOR` e salvar | Usuário criado na listagem com status `ATIVO` e `0` tentativas. | PASSED |
| **CT-MAN-006** | Gestão Admin | Desbloqueio de conta pelo `ADMIN` | Conta com status `BLOQUEADO` | 1. Logar como `ADMIN`<br>2. Editar usuário bloqueado em `/admin/usuarios`<br>3. Alterar status para `ATIVO` e salvar | Conta reativada (`ATIVO`), `tentativas_falha` zerado e evento `CONTA_DESBLOQUEADA` auditado. | PASSED |
| **CT-MAN-007** | RBAC | Bloqueio de acesso administrativo para `COLABORADOR` | Logado como `COLABORADOR` | 1. Tentar acessar `http://localhost:8080/admin/usuarios` pela URL | Sistema bloqueia o acesso exibindo página de erro `403` (Acesso Negado). | PASSED |
| **CT-MAN-008** | RBAC | Acesso de leitura à auditoria para `AUDITOR` | Logado como `AUDITOR` | 1. Acessar `/auditoria`<br>2. Filtrar logs por tipo de evento | Exibe listagem paginada de logs sem permitir acesso a `/admin/usuarios`. | PASSED |
| **CT-MAN-009** | Auditoria | Rastreabilidade única de eventos de segurança | Eventos executados nos CTs anteriores | 1. Logar como `ADMIN` e abrir `/auditoria` | Registra 1 entrada por evento (`LOGIN_FALHA`, `CONTA_BLOQUEADA`, `CONTA_DESBLOQUEADA`, `LOGIN_SUCESSO`) com IP e timestamp. | PASSED |
| **CT-MAN-010** | Perfil & Sessão | Alteração de senha e logout seguro com CSRF | Usuário autenticado | 1. Acessar `/perfil` e alterar senha<br>2. Clicar em **Sair** na sidebar | Registra `SENHA_ALTERADA` na auditoria e encerra sessão redirecionando para `/login?logout`. | PASSED |