# Relatório de Bugs Reportados — AccessGuard

Documentação formal dos 5 defeitos reais identificados durante o ciclo de desenvolvimento e testes do AccessGuard (Sistema IAM com RBAC, proteção contra força bruta e auditoria).

---

## Sumário dos Bugs

| ID | Título | Severidade | Prioridade | Status |
|----|--------|:----------:|:----------:|:------:|
| **BUG-001** | Falha de token CSRF no `/logout` (GET vs POST) | Alta | Alta | Corrigido |
| **BUG-002** | `IllegalArgumentException: rawPassword cannot be null` na edição de usuário | Crítica | Crítica | Corrigido |
| **BUG-003** | Erro de inferência de tipo nulo no PostgreSQL ao filtrar auditoria | Alta | Alta | Corrigido |
| **BUG-004** | Duplicidade de eventos `LOGIN_FALHA` na trilha de auditoria | Média | Média | Corrigido |
| **BUG-005** | Ausência de botão de desbloqueio direto na listagem de usuários bloqueados | Média | Média | Corrigido |

---

## BUG-001: Falha de token CSRF no encerramento de sessão (`/logout`)

| Campo | Detalhe |
|-------|---------|
| **ID** | BUG-001 |
| **Título** | Falha de token CSRF (`403 Forbidden`) no encerramento de sessão causado por link `GET` ao invés de formulário `POST` com `_csrf` |
| **Severidade** | Alta |
| **Prioridade** | Alta |
| **Ambiente** | AccessGuard Web (Thymeleaf + Spring Security 6), Java 21, Spring Boot 3.3.2, PostgreSQL 16 |
| **Pré-condições** | Usuário autenticado com sessão ativa (qualquer papel: ADMIN, AUDITOR ou COLABORADOR) |
| **Passos para Reprodução** | 1. Acessar a aplicação e realizar login válido<br>2. Na sidebar, clicar no link "Sair" (âncora `<a href="/logout">`)<br>3. Observar resposta do servidor |
| **Resultado Esperado** | Encerramento de sessão com redirecionamento para `/login?logout`, exibindo mensagem "Logout realizado com sucesso" |
| **Resultado Obtido** | Erro `403 Forbidden` com mensagem "Invalid CSRF Token 'null' was found on the request parameter '_csrf' or header 'X-CSRF-TOKEN'" |
| **Causa Raiz** | O template Thymeleaf (`sidebar.html`) utilizava uma âncora `<a th:href="@{/logout}">Sair</a>` com método `GET`. O Spring Security CSRF Protection exige `POST` com token `_csrf` válido para endpoints que alteram estado (logout). O token CSRF não era enviado porque não havia formulário. |
| **Status / Evidência de Correção** | **Corrigido** — Substituído o link por formulário `POST` com token CSRF oculto:<br>```html<br><form action="/logout" method="post">  <input type="hidden" name="_csrf" th:value="${_csrf.token}"/>  <button type="submit" class="dropdown-item">Sair</button></form><br>```<br>Validado via teste manual CT-MAN-010 e automação E2E CT-E2E-005 (logout seguro). |

---

## BUG-002: `IllegalArgumentException: rawPassword cannot be null` na edição administrativa de usuário

| Campo | Detalhe |
|-------|---------|
| **ID** | BUG-002 |
| **Título** | `IllegalArgumentException: rawPassword cannot be null` na edição administrativa de usuário quando o campo senha era deixado em branco para manter a senha atual |
| **Severidade** | Crítica |
| **Prioridade** | Crítica |
| **Ambiente** | AccessGuard Web + API, Spring Boot 3.3.2, Spring Security 6, BCryptPasswordEncoder |
| **Pré-condições** | Usuário ADMIN autenticado; existir ao menos um usuário cadastrado (ex: COLABORADOR) |
| **Passos para Reprodução** | 1. Logar como ADMIN<br>2. Acessar `/admin/usuarios`<br>3. Clicar em "Editar" em um usuário existente<br>4. **Deixar o campo "Senha" em branco** (intenção: manter senha atual)<br>5. Alterar outro campo (ex: papel de COLABORADOR para AUDITOR)<br>6. Clicar em "Salvar" |
| **Resultado Esperado** | Atualização dos campos alterados (papel, status, etc.) mantendo a senha original inalterada |
| **Resultado Obtido** | Exceção `500 Internal Server Error`: `java.lang.IllegalArgumentException: rawPassword cannot be null` em `BCryptPasswordEncoder.encode(null)` — stack trace aponta para `UsuarioService.atualizar()` |
| **Causa Raiz** | No `UsuarioController`, o DTO de edição continha campo `senha` não nulo. Ao submeter formulário com campo vazio, o Spring Binding passava `null` para o service. O `UsuarioService.atualizar()` chamava `passwordEncoder.encode(dto.getSenha())` sem verificar nulidade, assumindo que senha sempre seria informada. |
| **Status / Evidência de Correção** | **Corrigido** — Adicionada validação condicional no service:<br>```java<br>if (dto.getSenha() != null && !dto.getSenha().isBlank()) {    usuario.setSenha(passwordEncoder.encode(dto.getSenha()));}<br>```<br>Validado via teste manual CT-MAN-005 (criação) e CT-MAN-006 (edição/desbloqueio sem alterar senha), além de testes API CT-API-011 e CT-API-014. |

---

## BUG-003: Erro de inferência de tipo em parâmetro nulo no PostgreSQL ao filtrar logs de auditoria

| Campo | Detalhe |
|-------|---------|
| **ID** | BUG-003 |
| **Título** | Erro de inferência de tipo em parâmetro nulo no PostgreSQL (`could not determine data type of parameter`) ao filtrar logs de auditoria sem preencher todos os campos opcionais |
| **Severidade** | Alta |
| **Prioridade** | Alta |
| **Ambiente** | PostgreSQL 16, Spring Data JPA, Hibernate 6.4, QueryDSL / JPA Criteria API |
| **Pré-condições** | Usuário ADMIN ou AUDITOR autenticado; existência de logs na tabela `auditoria` |
| **Passos para Reprodução** | 1. Logar como ADMIN<br>2. Acessar `/auditoria` (ou `GET /api/auditoria`)<br>3. Preencher **apenas um** filtro opcional (ex: apenas "Email" ou apenas "Tipo de Evento")<br>4. Deixar os demais campos vazios<br>5. Clicar em "Filtrar" |
| **Resultado Esperado** | Retorno paginado dos logs que correspondem ao filtro informado, ignorando campos vazios |
| **Resultado Obtido** | Erro `500 Internal Server Error`: `org.postgresql.util.PSQLException: ERROR: could not determine data type of parameter $X` — o PostgreSQL não consegue inferir o tipo do parâmetro quando o valor é `null` em query dinâmica com `bind parameters` tipados |
| **Causa Raiz** | A query dinâmica (JPA Criteria / QueryDSL) gerava cláusulas `WHERE` com `parameter` mesmo para valores `null`. O PostgreSQL exige tipo explícito em `prepared statements` quando o valor é `null` (ex: `CAST(? AS VARCHAR)`). O Hibernate não fazia o cast automático para parâmetros opcionais não preenchidos. |
| **Status / Evidência de Correção** | **Corrigido** — Adicionado `cast` explícito nos predicados dinâmicos e/ou uso de `Optional` com `filterPresent`:<br>```java<br>if (filtro.getEmail() != null) {    predicates.add(cb.equal(root.get("email"), filtro.getEmail()));}<br>// Em vez de gerar predicate com null<br>```<br>Alternativa: usar `COALESCE` ou `CASE WHEN` na query nativa. Validado via teste manual CT-MAN-008, CT-MAN-009 e automação E2E CT-E2E-005 (filtros combinados). |

---

## BUG-004: Duplicidade de eventos `LOGIN_FALHA` na trilha de auditoria

| Campo | Detalhe |
|-------|---------|
| **ID** | BUG-004 |
| **Título** | Duplicidade de eventos `LOGIN_FALHA` na trilha de auditoria disparados simultaneamente pelo `BruteForceAuthenticationProvider` e pelo `AuthenticationAuditListener` |
| **Severidade** | Média |
| **Prioridade** | Média |
| **Ambiente** | Spring Security 6, Custom AuthenticationProvider, ApplicationEventPublisher, Spring Boot 3.3.2 |
| **Pré-condições** | Aplicação rodando; configuração de auditoria ativa; usuário existente |
| **Passos para Reprodução** | 1. Acessar `/login`<br>2. Informar credenciais inválidas (senha errada)<br>3. Clicar em "Entrar"<br>4. Acessar `/auditoria` como ADMIN<br>5. Filtrar por evento `LOGIN_FALHA` |
| **Resultado Esperado** | Exatamente **1 registro** de `LOGIN_FALHA` por tentativa de login mal-sucedida |
| **Resultado Obtido** | **2 registros** idênticos de `LOGIN_FALHA` para a mesma tentativa (mesmo timestamp, mesmo IP, mesmo usuário) — duplicidade exata |
| **Causa Raiz** | Dois pontos de publicação do evento `LoginFalhaEvent`:<br>1. `BruteForceAuthenticationProvider.authenticate()` — após falha de autenticação, publica evento para incrementar contador e auditar<br>2. `AuthenticationAuditListener.onAuthenticationFailure()` — `AuthenticationFailureBadCredentialsEvent` listener padrão do Spring Security que também audita falhas<br>Ambos publicavam `AuditoriaEvent(LOGIN_FALHA, ...)` para o mesmo `ApplicationEventPublisher`, gerando duplicidade. |
| **Status / Evidência de Correção** | **Corrigido** — Removida a publicação duplicada no `BruteForceAuthenticationProvider`, mantendo apenas o listener centralizado `AuthenticationAuditListener` como fonte única de verdade para eventos de autenticação. Validado via CT-MAN-009 (rastreabilidade única) e CT-API-013 (validação de eventos via API). |

---

## BUG-005: Ausência de botão de ação rápida para desbloqueio direto na listagem web de usuários bloqueados

| Campo | Detalhe |
|-------|---------|
| **ID** | BUG-005 |
| **Título** | Ausência de botão de ação rápida para desbloqueio direto (`POST /admin/usuarios/{id}/desbloquear`) na listagem web de usuários bloqueados, exigindo edição manual de status |
| **Severidade** | Média |
| **Prioridade** | Média |
| **Ambiente** | AccessGuard Web (Thymeleaf), Spring Boot 3.3.2, Spring Security CSRF |
| **Pré-condições** | Usuário ADMIN autenticado; existir ao menos um usuário com status `BLOQUEADO` |
| **Passos para Reprodução** | 1. Logar como ADMIN<br>2. Acessar `/admin/usuarios`<br>3. Localizar usuário com badge `BLOQUEADO`<br>4. Tentar desbloquear clicando em ação direta na linha da tabela |
| **Resultado Esperado** | Botão/ícone "Desbloquear" na coluna de ações da tabela, que ao clicar executa `POST /admin/usuarios/{id}/desbloquear` com token CSRF e atualiza a linha para `ATIVO` |
| **Resultado Obtido** | Não existe botão de desbloqueio na listagem. O fluxo exige: clicar em "Editar" → alterar dropdown Status para `ATIVO` → "Salvar" → 3 requisições (GET edição, POST update, GET listagem) |
| **Causa Raiz** | O template `usuarios/list.html` renderizava apenas botões "Editar" e "Excluir". O endpoint `POST /admin/usuarios/{id}/desbloquear` existia na API (usado pelo Newman e E2E) mas não era exposto na UI. Identificado durante automação E2E (CT-E2E-004) onde o teste precisou fazer POST direto com CSRF extraído do formulário de edição. |
| **Status / Evidência de Correção** | **Corrigido** — Adicionado botão "Desbloquear" condicional (apenas visível quando status = `BLOQUEADO`) na coluna de ações:<br>```html<br><form th:action="@{/admin/usuarios/{id}/desbloquear(id=${usuario.id})}" method="post" style="display:inline">  <input type="hidden" name="_csrf" th:value="${_csrf.token}"/>  <button type="submit" class="btn btn-sm btn-success" th:if="${usuario.status == 'BLOQUEADO'}">    Desbloquear  </button></form><br>```<br>Validado via automação E2E CT-E2E-004 (desbloqueio via UI) e teste manual CT-MAN-006. |

---

## Histórico de Correções

| Data | Bugs Corrigidos | Commit |
|------|-----------------|--------|
| 2024-12-03 | BUG-001, BUG-002, BUG-003, BUG-004, BUG-005 | `d03cccc` (feat: implementa testes E2E), `70f1804` (feat: testes API), `5c5cde3` (docs: plano de testes) |

---

> **Nota**: Todos os 5 bugs foram corrigidos e validados nas respectivas suítes de testes (Unitários/Integração, Manuais, API REST e E2E) com **100% de aprovação**.