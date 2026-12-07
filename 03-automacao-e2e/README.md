# 03-automacao-e2e - Testes E2E Automatizados com Pytest + Playwright

## Visão Geral

Este diretório contém a suíte de testes End-to-End (E2E) para a aplicação **AccessGuard**, implementada com **Pytest** e **Playwright** seguindo rigorosamente o padrão **Page Object Model (POM)**.

Os testes validam os principais fluxos de autenticação, autorização (RBAC), proteção contra força bruta e auditoria da aplicação web.

---

## Estrutura do Projeto

```
03-automacao-e2e/
├── requirements.txt       # Dependências Python
├── pytest.ini            # Configuração do Pytest
├── conftest.py           # Fixtures compartilhadas
├── pages/                # Page Objects (POM)
│   ├── __init__.py
│   ├── base_page.py      # Classe base com utilitários
│   ├── login_page.py     # Página de login
│   ├── dashboard_page.py # Dashboard e navegação
│   ├── usuarios_page.py  # Admin: gestão de usuários
│   └── auditoria_page.py # Auditoria de acessos
├── tests/                # Casos de teste
│   ├── test_login.py       # CT-E2E-001, CT-E2E-002
│   ├── test_rbac.py        # CT-E2E-003 (2 cenários)
│   ├── test_brute_force.py # CT-E2E-004
│   └── test_auditoria.py   # CT-E2E-005
└── relatorio_e2e.html    # Relatório HTML auto-gerado
```

---

## Casos de Teste Implementados

| ID | Descrição | Arquivo | Status |
|----|-----------|---------|--------|
| **CT-E2E-001** | Login admin sucesso + verificação dashboard/sidebar | `test_login.py` | ✅ |
| **CT-E2E-002** | Login inválido - alerta de erro | `test_login.py` | ✅ |
| **CT-E2E-003a** | RBAC: COLABORADOR não vê menus admin | `test_rbac.py` | ✅ |
| **CT-E2E-003b** | RBAC: COLABORADOR bloqueado ao acessar `/admin/usuarios` diretamente | `test_rbac.py` | ✅ |
| **CT-E2E-004** | Força bruta: criar usuário → 3 falhas → bloqueio → admin desbloqueia → reativação | `test_brute_force.py` | ✅ |
| **CT-E2E-005** | Auditoria: filtros (email, evento, IP, data) + logout seguro CSRF | `test_auditoria.py` | ✅ |

---

## Pré-requisitos

- **Python 3.11+**
- **AccessGuard rodando localmente** em `http://localhost:8080`
- **Usuários de teste pré-existentes** no banco:
  - `admin@accessguard.com` / `Admin@123` (ADMIN)
  - `auditor@accessguard.com` / `Auditor@123` (AUDITOR)
  - `colab@accessguard.com` / `Colab@123` (COLABORADOR)

> **Nota**: O teste CT-E2E-004 cria seu próprio usuário dinamicamente via UI.

---

## Instalação e Execução

### 1. Criar e ativar ambiente virtual

```bash
cd 03-automacao-e2e
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows
```

### 2. Instalar dependências

```bash
pip install -r requirements.txt
playwright install chromium
```

### 3. Executar todos os testes

```bash
pytest -v --html=relatorio_e2e.html --self-contained-html
```

### 4. Executar teste específico

```bash
# Apenas testes de login
pytest tests/test_login.py -v

# Apenas força bruta
pytest tests/test_brute_force.py -v

# Com relatório HTML
pytest tests/test_brute_force.py -v --html=relatorio_e2e.html --self-contained-html
```

### 5. Modo headless (padrão) vs headed

```bash
# Headless (padrão, CI/CD)
HEADLESS=true pytest tests/ -v

# Headed (ver navegador)
HEADLESS=false pytest tests/ -v
```

---

## Configuração

### `pytest.ini`

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --strict-markers --tb=short
base_url = http://localhost:8080
markers =
    login: testes de login
    rbac: testes de RBAC
    brute_force: teste de força bruta
    auditoria: testes de auditoria
```

### Variáveis de Ambiente

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `BASE_URL` | `http://localhost:8080` | URL base da aplicação |
| `HEADLESS` | `true` | Executa navegador em modo headless |
| `VIEWPORT_WIDTH` | `1280` | Largura da viewport |
| `VIEWPORT_HEIGHT` | `720` | Altura da viewport |

---

## Page Object Model (POM)

### Princípios

1. **Uma classe por página** - Encapsula seletores e ações
2. **Herança de `BasePage`** - Utilitários comuns (navegação, espera, preenchimento)
3. **Seletores `data-testid`** - Contrato estável com templates Thymeleaf
4. **Métodos fluentes** - Retornam `self` para chaining

### Exemplo: `LoginPage`

```python
class LoginPage(BasePage):
    URL = "/login"
    EMAIL_INPUT = "[data-testid='input-email']"
    PASSWORD_INPUT = "[data-testid='input-password']"
    LOGIN_BUTTON = "[data-testid='btn-login']"
    LOGIN_FORM = "[data-testid='login-form']"
    ERROR_ALERT = "[data-testid='login-error']"

    def open(self) -> "LoginPage":
        self.navigate(self.URL)
        expect(self.page.locator(self.LOGIN_FORM)).to_be_visible()
        return self

    def login_expecting_success(self, email: str, password: str) -> None:
        self.fill_field(self.EMAIL_INPUT, email)
        self.fill_field(self.PASSWORD_INPUT, password)
        self.page.click(self.LOGIN_BUTTON)
        self.wait_for_url_contains("/dashboard")
```

### Fixtures (conftest.py)

```python
# Sessão: browser compartilhado
@pytest.fixture(scope="session")
def browser(playwright_instance):
    browser = playwright_instance.chromium.launch(headless=HEADLESS)
    yield browser
    browser.close()

# Função: contexto isolado por teste
@pytest.fixture(scope="function")
def context(browser):
    context = browser.new_context(
        base_url=BASE_URL,
        viewport={"width": 1280, "height": 720},
        locale="pt-BR",
        timezone_id="America/Sao_Paulo",
    )
    yield context
    context.close()

# Função: page com base_url configurado
@pytest.fixture(scope="function")
def page(context):
    page = context.new_page()
    page.set_default_timeout(10000)
    yield page
```

---

## Detalhes dos Testes

### CT-E2E-001: Login Admin Sucesso
- Abre `/login`
- Preenche credenciais admin válidas
- Verifica redirecionamento para `/dashboard`
- Valida papel (ADMIN) e status (ATIVO) no dashboard
- Verifica menus admin visíveis na sidebar

### CT-E2E-002: Login Inválido
- Tenta login com credenciais incorretas
- Verifica permanência na página de login
- Valida mensagem de erro via `[data-testid='login-error']`

### CT-E2E-003: RBAC UI
**Cenário A - Menus Ocultos**
- Login como COLABORADOR
- Verifica ausência de menus Admin e Auditoria
- Verifica presença de menu Perfil

**Cenário B - Acesso Direto Bloqueado**
- Login como COLABORADOR
- Navega diretamente para `/admin/usuarios`
- Verifica que conteúdo admin não é renderizado

### CT-E2E-004: Força Bruta e Desbloqueio (Fluxo Complexo)
1. **Setup**: Login admin → cria usuário COLABORADOR via UI
2. **Ataque**: Novo contexto (navegador limpo) → 3 logins com senha errada
3. **Verificação**: Conta bloqueada (login com senha correta falha)
4. **Desbloqueio**: Contexto admin → busca usuário → POST `/admin/usuarios/{id}/desbloquear` com CSRF
5. **Reativação**: Novo contexto → login com senha correta funciona

> **Nota técnica**: O botão "Desbloquear" não renderiza consistentemente no template. O teste usa POST direto com token CSRF extraído do formulário de edição.

### CT-E2E-005: Auditoria + Logout CSRF
- Login admin → navega para `/auditoria`
- Testa filtros: email, evento (LOGIN_SUCESSO), IP, intervalo de datas
- Verifica contagem e conteúdo dos logs filtrados
- Logout via formulário na sidebar (protegido por CSRF)
- Verifica redirecionamento para `/login?logout` com mensagem de sucesso
- Tenta acessar `/dashboard` sem sessão → redireciona para login

---

## Relatório HTML

Após execução, o arquivo `relatorio_e2e.html` é gerado com:
- Resumo de testes (passed/failed)
- Detalhes de cada teste com logs
- Tempo de execução
- Captura de erros (se houver)

Abrir no navegador:
```bash
xdg-open relatorio_e2e.html  # Linux
open relatorio_e2e.html      # macOS
start relatorio_e2e.html     # Windows
```

---

## Solução de Problemas

### Erro: "Browser not found"
```bash
playwright install chromium
```

### Erro: "Connection refused" em `http://localhost:8080`
- Verifique se o AccessGuard está rodando: `./mvnw spring-boot:run` (no diretório do projeto Java)

### Testes flaky (instáveis)
- Aumente timeouts no `conftest.py`: `page.set_default_timeout(15000)`
- Verifique se a aplicação não está sobrecarregada

### CSRF token não encontrado
- O template deve usar `th:action` nos formulários POST
- Spring Security adiciona automaticamente o token `_csrf` como hidden input

---

## Boas Práticas Aplicadas

- ✅ **POM estrito** - Zero duplicação de seletores
- ✅ **Fixtures hierárquicos** - Browser (session) → Context (function) → Page (function)
- ✅ **Isolamento de testes** - Cada teste usa contexto limpo quando necessário
- ✅ **Seletores estáveis** - `data-testid` nos templates Thymeleaf
- ✅ **Relatório auto-contido** - `--self-contained-html` para portabilidade
- ✅ **Marcadores de dependência** - `@pytest.mark.dependency` para ordem lógica
- ✅ **Configuração via env vars** - `HEADLESS`, `BASE_URL` para CI/CD

---

## Referências

- [Playwright Python Docs](https://playwright.dev/python/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Page Object Model Pattern](https://martinfowler.com/bliki/PageObject.html)
- [Spring Security CSRF](https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html)