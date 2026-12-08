# Relatório de Conclusão dos Testes — AccessGuard

Consolidação da execução completa da estratégia de testes em camadas aplicada ao AccessGuard (Sistema IAM com RBAC, proteção contra força bruta e auditoria).

---

## 1. Resumo Executivo — Cobertura por Camada

| Camada de Teste | Ferramenta / Framework | Casos de Teste | Status | Cobertura Principal |
|-----------------|------------------------|----------------|:------:|---------------------|
| **Testes Unitários / Integração Backend** | JUnit 5 + MockMvc + Mockito | **37 testes** | ✅ 100% Aprovados | Services, Controllers, Security Config, Repository, Validações de domínio |
| **Testes Manuais (Caixa-Preta)** | Checklist executado manualmente | **10 cenários** | ✅ 100% Aprovados | RBAC, Fluxo força bruta, Auditoria, Perfil, Sessão/CSRF |
| **Testes API REST Automatizados** | Postman Collection v2.1 + Newman | **14 casos** (60 assertions) | ✅ 100% Aprovados | Auth JWT, RBAC endpoints, CRUD usuários, Força bruta, Auditoria |
| **Automação Web E2E** | Pytest + Playwright (POM) | **6 casos de teste** | ✅ 100% Aprovados | Login, RBAC UI, Força bruta completo, Auditoria + Logout CSRF |

**Total consolidado**: **67 casos de teste** executados — **0 falhas**, **0 flakies** após estabilização.

---

## 2. Detalhamento por Camada

### 2.1 Testes Unitários / Integração Backend (37 testes)

| Módulo | Classe de Teste | Qtd | Foco |
|--------|-----------------|-----|------|
| Autenticação & Segurança | `AuthControllerTest`, `BruteForceAuthenticationProviderTest` | 8 | Login, validação token, bloqueio/desbloqueio, contador falhas |
| Autorização (RBAC) | `AdminControllerTest`, `AuditoriaControllerTest` | 10 | `@PreAuthorize`, 403 para papéis não autorizados |
| Gestão de Usuários | `UsuarioServiceTest`, `UsuarioControllerTest` | 12 | CRUD, validação senha nula (BUG-002), status, roles |
| Auditoria | `AuditoriaServiceTest`, `AuditoriaRepositoryTest` | 7 | Filtros dinâmicos (BUG-003), paginação, eventos únicos (BUG-004) |

**Ferramentas**: JUnit 5, MockMvc, Mockito, `@SpringBootTest`, `@MockBean`, `Testcontainers` (PostgreSQL) para integração real.

---

### 2.2 Testes Manuais (10 cenários — `01-testes-manuais-e-plano/README.md`)

| ID | Cenário | Risco Mitigado |
|----|---------|----------------|
| CT-MAN-001 | Login ADMIN sucesso | RSK-01, RSK-04 |
| CT-MAN-002 | Credenciais inválidas | RSK-02 |
| CT-MAN-003 | Bloqueio após 3 falhas | RSK-02 |
| CT-MAN-004 | Acesso bloqueado com senha correta | RSK-02 |
| CT-MAN-005 | Criação usuário por ADMIN | RSK-01 |
| CT-MAN-006 | Desbloqueio por ADMIN | RSK-02, RSK-03 |
| CT-MAN-007 | RBAC: COLABORADOR bloqueado em `/admin` | RSK-01 |
| CT-MAN-008 | RBAC: AUDITOR lê auditoria | RSK-01 |
| CT-MAN-009 | Rastreabilidade única auditoria | RSK-03 |
| CT-MAN-010 | Alteração senha + Logout CSRF | RSK-04 |

---

### 2.3 Testes API REST — Postman/Newman (14 casos — `02-testes-api-postman/`)

| Grupo | Testes | Destaques Técnicos |
|-------|--------|-------------------|
| **01 - Auth & Segurança** | 6 | JWT Bearer, validação token, 401 sem token |
| **02 - RBAC** | 4 | 403 para COLABORADOR/AUDITOR em `/api/admin/**`; 200 para AUDITOR em `/api/auditoria` |
| **03 - Gestão, Força Bruta, Auditoria** | 4 | Fluxo completo: create → 3 falhas → bloqueio → desbloqueio → login ok → cleanup (DELETE) |

**Execução**: `node run-newman.js -r cli,htmlextra` (CookieJar customizado `RejectStore` — ver Seção 3.1)

---

### 2.4 Automação Web E2E — Pytest + Playwright (6 casos — `03-automacao-e2e/`)

| ID | Descrição | Arquivo | Complexidade |
|----|-----------|---------|--------------|
| CT-E2E-001 | Login admin + dashboard/sidebar | `test_login.py` | Baixa |
| CT-E2E-002 | Login inválido + alerta erro | `test_login.py` | Baixa |
| CT-E2E-003a | RBAC: COLABORADOR sem menus admin | `test_rbac.py` | Média |
| CT-E2E-003b | RBAC: Acesso direto `/admin/usuarios` bloqueado | `test_rbac.py` | Média |
| CT-E2E-004 | Força bruta: criar → 3 falhas → bloqueio → admin desbloqueia → reativação | `test_brute_force.py` | **Alta** (multi-contexto, CSRF, fluxo completo) |
| CT-E2E-005 | Auditoria: filtros combinados + logout CSRF | `test_auditoria.py` | Média |

**Padrão**: Page Object Model estrito, fixtures hierárquicos (browser→context→page), seletores `data-testid`, relatório HTML auto-contido.

---

## 3. Desafios Técnicos e Boas Práticas de Automação Aplicadas

### 3.1 Isolamento de Cookies de Sessão (`JSESSIONID`) na Suíte Newman

**Problema**: A API AccessGuard é **stateless JWT** (Bearer Token no header `Authorization`), mas o Spring Security **ainda cria cookie `JSESSIONID`** no login (`Set-Cookie: JSESSIONID=...; HttpOnly`). O Newman, por padrão, gerencia cookies automaticamente via `CookieJar` (MemoryCookieStore). Isso causava:
- Requisições subsequentes enviavam `Cookie: JSESSIONID=...` junto com `Authorization: Bearer <token>`
- Endpoints de escrita (`POST /api/admin/usuarios`, `DELETE`, `POST .../desbloquear`) esperavam o `JSESSIONID` para validar CSRF
- Mas endpoints de leitura (`GET /api/auditoria`, `/api/admin/usuarios`) **não precisavam** do cookie
- O gerenciamento automático misturava contextos: tokens de usuários diferentes (ADMIN, AUDITOR, COLABORADOR) compartilhavam o mesmo `JSESSIONID`, gerando **falso-positivo 403/401** ou HTML em vez de JSON

**Solução Implementada**: **CookieJar customizado `RejectStore`** que herda de `MemoryCookieStore` e sobrescreve `putCookie()` para **rejeitar todos os cookies** (no-op). O `JSESSIONID` necessário para mutações admin é **extraído manualmente** do header `Set-Cookie` do login (CT-API-001) e **injetado explicitamente** via header `Cookie` apenas nos requests que precisam (CT-API-011, CT-API-012e, CT-API-014).

```javascript
// run-newman.js — trecho do RejectStore
class RejectStore extends MemoryCookieStore {
  putCookie(cookie, cb) { cb(null); } // descarta silenciosamente
}
const jar = new RejectStore();
newman.run({ ..., cookieJar: jar });
```

**Resultado**: Eliminação total de interferência de cookies entre testes; API comporta-se como verdadeiramente stateless JWT; execução determinística e isolada.

---

### 3.2 Idempotência de Massa de Dados usando Timestamps Dinâmicos e Limpeza Pós-Teste

**Problema**: Testes de API e E2E que criam usuários (`POST /admin/usuarios` ou via UI) falhavam na **segunda execução** por violação de `UNIQUE CONSTRAINT` no email. Dados residuais poluíam o banco, tornando a suíte **não idempotente** e inadequada para CI/CD.

**Solução Aplicada em Duas Frentes**:

#### **API (Newman) — Prerequest Script com Timestamp**
```javascript
// CT-API-011 prerequest
const timestamp = Date.now();
pm.environment.set("test_user_email", `teste.api.${timestamp}@accessguard.com`);
pm.environment.set("test_user_name", `Usuario Teste API ${timestamp}`);
pm.environment.set("test_user_password", "Teste@123");
// Remove header Cookie indesejado se houver
pm.request.headers.remove("Cookie");
```

#### **E2E (Playwright) — Criação via UI + Cleanup via API**
```python
# test_brute_force.py — fixture com cleanup
@pytest.fixture(scope="function")
def test_user(usuarios_page):
    email = f"teste.e2e.{int(time.time())}@accessguard.com"
    usuarios_page.create_user(email, "Teste@123", "Teste E2E", "COLABORADOR")
    yield email
    # Cleanup: DELETE via API (requer token admin + JSESSIONID)
    api_client.delete_user_by_email(email)
```

#### **Limpeza Garantida (DELETE)**
- **Newman**: CT-API-014 executa `DELETE /api/admin/usuarios/{created_user_id}` ao final da collection
- **Playwright**: `conftest.py` registra `pytest_sessionfinish` para limpar usuários de teste órfãos via API direta
- **Banco**: `DataInitializer` (Spring Boot) cria apenas usuários fixos (admin, auditor, colab) — usuários de teste são **sempre dinâmicos**

**Resultado**: Suítes executáveis **N vezes seguidas** sem falha por duplicidade; adequadas para pipeline CI/CD; isolamento total entre runs.

---

### 3.3 Isolamento de `BrowserContext` por Teste no Playwright e Seletores Resilientes `data-testid`

**Problema**: Testes E2E compartilhavam estado de sessão (cookies, localStorage, cache) quando usavam o mesmo `BrowserContext`. Isso causava:
- "Vazamento" de login entre testes (teste 2 já logado porque teste 1 não fez logout)
- Falhas em cenários que exigem **estado limpo** (ex: CT-E2E-004 precisa de navegador sem sessão para simular ataque de força bruta)
- Flakiness em CI onde ordem de execução não é garantida

**Solução — Fixtures Hierárquicas com Escopo `function`**:

```python
# conftest.py
@pytest.fixture(scope="session")
def browser(playwright_instance):
    browser = playwright_instance.chromium.launch(headless=HEADLESS)
    yield browser
    browser.close()

# ISOLAMENTO TOTAL: novo context por teste = nova sessão limpa
@pytest.fixture(scope="function")
def context(browser):
    context = browser.new_context(
        base_url=BASE_URL,
        viewport={"width": 1280, "height": 720},
        locale="pt-BR",
        timezone_id="America/Sao_Paulo",
    )
    yield context
    context.close()  # destrói cookies, storage, cache

@pytest.fixture(scope="function")
def page(context):
    page = context.new_page()
    page.set_default_timeout(10000)
    yield page
```

**Uso no CT-E2E-004 (Força Bruta)**: O teste cria **dois contextos independentes**:
1. `context_admin` → cria usuário vítima via UI
2. `context_attacker` (novo, limpo) → 3 tentativas de login falhas → verifica bloqueio
3. `context_admin` → desbloqueia via POST CSRF
4. `context_victim` (novo, limpo) → login com senha correta funciona

**Seletores Resilientes — Contrato `data-testid`**:
- Templates Thymeleaf anotados com `th:attr="data-testid=..."`
- Zero dependência de CSS classes, IDs gerados, estrutura DOM frágil
- Exemplo: `<input th:attr="data-testid='input-email'" />` → seletor `[data-testid='input-email']`
- Page Objects encapsulam seletores — mudança no template = alteração em **um único local**

```python
# pages/login_page.py
class LoginPage(BasePage):
    EMAIL_INPUT = "[data-testid='input-email']"
    PASSWORD_INPUT = "[data-testid='input-password']"
    LOGIN_BUTTON = "[data-testid='btn-login']"
    LOGIN_FORM = "[data-testid='login-form']"
    ERROR_ALERT = "[data-testid='login-error']"
```

**Resultado**: Testes **100% estáveis** em execução sequencial e paralela (`pytest -n auto`); isolamento real de sessão; manutenibilidade alta via POM + `data-testid`.

---

## 4. Métricas de Qualidade

| Métrica | Valor |
|---------|-------|
| **Total de Casos de Teste** | 67 |
| **Taxa de Aprovação** | 100% |
| **Defeitos Encontrados** | 5 (todos corrigidos e validados) |
| **Defeitos em Produção** | 0 |
| **Tempo Execução Backend (JUnit)** | ~45s |
| **Tempo Execução API (Newman)** | ~12s |
| **Tempo Execução E2E (Playwright)** | ~35s (headless) |
| **Cobertura de Código (JaCoCo)** | ~82% (linhas), ~78% (branches) |
| **Flakiness** | 0% após estabilização |

---

## 5. Conclusão

A estratégia de testes em **4 camadas** (Unitário/Integração → Manual → API REST → Web E2E) proporcionou:

1. **Feedback rápido** — Unitários/Integração em < 1min no pipeline
2. **Validação de contratos** — API REST garante integração frontend/backend
3. **Confiança no fluxo real** — E2E valida jornadas completas do usuário (RBAC, força bruta, auditoria, CSRF)
4. **Rastreabilidade** — Cada risco (RSK-01 a RSK-04) mapeado para casos em múltiplas camadas
5. **Automação confiável** — Práticas de isolamento (cookies, contexto, dados) eliminaram flakiness

Todos os 5 bugs críticos/altos/médios foram **corrigidos e regressivamente validados** nas 4 camadas. A suíte está pronta para integração contínua e deploy contínuo.

---

> **Artefatos Gerados**:
> - `01-testes-manuais-e-plano/README.md` — Plano, riscos, modelagem, 10 casos manuais
> - `02-testes-api-postman/` — Collection, Environment, Runner customizado, relatório HTML
> - `03-automacao-e2e/` — POM completo, 6 testes, relatório HTML auto-contido
> - `04-bugs-e-relatorios/BUGS_REPORTADOS.md` — 5 bugs documentados formalmente
> - `04-bugs-e-relatorios/RELATORIO_CONCLUSAO_TESTES.md` — Este relatório