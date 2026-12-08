# AccessGuard-QA-Portfolio

Portfólio de Qualidade de Software demonstrando uma estratégia completa de testes em camadas aplicada ao **AccessGuard** — sistema IAM (Identity & Access Management) com RBAC, proteção contra força bruta e trilha de auditoria.

---

## Visão Geral da Arquitetura de Testes

**Princípios**:
- **Pirâmide de testes** invertida para contexto web: base sólida de unitários/integração, API para contratos, E2E para jornadas críticas
- **Rastreabilidade total**: 4 riscos (RSK-01 a RSK-04) → modelagem (Tabela Decisão, Transição Estados, Valor Limite) → casos em 4 camadas
- **Automação confiável**: isolamento de cookies (JWT stateless), idempotência de massa de dados, `BrowserContext` por teste, seletores `data-testid`

---

## Demonstrativos (GIFs)

| Demonstrativo | Descrição | Arquivo |
|---------------|-----------|---------|
| Automação E2E Playwright | Execução completa dos 6 testes E2E (headless) | `assets/01-automacao-e2e-playwright.gif` |
| Automação API Newman | Execução da collection Postman com 14 testes | `assets/02-automacao-api-newman.gif` |
| Relatórios de Execução | Relatórios HTML (Newman htmlextra + Pytest HTML) | `assets/03-relatorios-execucao.gif` |



## Árvore de Diretórios

```
AccessGuard-QA-Portfolio/
├── 01-testes-manuais-e-plano/
│   └── README.md                    # Plano de testes, riscos, modelagem, 10 casos manuais
├── 02-testes-api-postman/
│   ├── AccessGuard_Postman_Collection.json   # Collection v2.1 (14 testes)
│   ├── AccessGuard_Environment.json          # Variáveis de ambiente
│   ├── run-newman.js                         # Runner customizado (RejectStore CookieJar)
│   ├── relatorio-newman.html                 # Relatório HTML (gerado)
│   └── README.md                             # Documentação da suíte API
├── 03-automacao-e2e/
│   ├── requirements.txt              # Dependências Python
│   ├── pytest.ini                   # Configuração Pytest
│   ├── conftest.py                  # Fixtures (browser→context→page isolado)
│   ├── pages/                       # Page Objects (POM)
│   │   ├── __init__.py
│   │   ├── base_page.py
│   │   ├── login_page.py
│   │   ├── dashboard_page.py
│   │   ├── usuarios_page.py
│   │   └── auditoria_page.py
│   ├── tests/
│   │   ├── test_login.py            # CT-E2E-001, CT-E2E-002
│   │   ├── test_rbac.py             # CT-E2E-003a, CT-E2E-003b
│   │   ├── test_brute_force.py      # CT-E2E-004 (fluxo complexo)
│   │   └── test_auditoria.py        # CT-E2E-005
│   ├── relatorio_e2e.html           # Relatório HTML auto-contido
│   └── README.md                    # Documentação da suíte E2E
├── 04-bugs-e-relatorios/
│   ├── BUGS_REPORTADOS.md           # 5 bugs documentados formalmente
│   └── RELATORIO_CONCLUSAO_TESTES.md # Este relatório consolidado
├── assets/                          # GIFs demonstrativos (ver seção acima)
└── README.md                        # Este arquivo
```

---

## Métricas Consolidadas de Testes

| Camada | Ferramenta | Casos | Assertions | Status | Tempo (approx) |
|--------|------------|-------|------------|:------:|----------------|
| **Backend Unit/Integration** | JUnit 5 + MockMvc | 37 | ~180 | ✅ 100% | 45s |
| **Manuais (Caixa-Preta)** | Checklist executado | 10 | — | ✅ 100% | 25 min |
| **API REST** | Postman/Newman | 14 | 60 | ✅ 100% | 12s |
| **Web E2E** | Pytest + Playwright | 6 | ~45 | ✅ 100% | 35s |
| **TOTAL** | — | **67** | **~285** | **✅ 100%** | **~2 min** |

**Cobertura de Código (JaCoCo)**: ~82% linhas • ~78% branches  
**Defeitos Encontrados**: 5 (todos corrigidos e validados regressivamente)  
**Flakiness**: 0% após estabilização

---

## Resumo dos 5 Bugs Documentados

| ID | Título | Severidade | Causa Raiz | Correção |
|----|--------|:----------:|------------|----------|
| **BUG-001** | Falha CSRF no `/logout` (GET vs POST) | Alta | Link `<a>` ao invés de `<form method="post">` com `_csrf` | Formulário POST com token CSRF |
| **BUG-002** | `rawPassword cannot be null` ao editar usuário | Crítica | `passwordEncoder.encode(null)` sem checar campo vazio | Validação condicional no service |
| **BUG-003** | Erro tipo nulo no PostgreSQL ao filtrar auditoria | Alta | Query dinâmica gerava predicate com `null` sem cast | Predicates apenas para valores não-nulos |
| **BUG-004** | Duplicidade `LOGIN_FALHA` na auditoria | Média | Dois publicadores: `BruteForceAuthProvider` + `AuthAuditListener` | Centralizado no listener único |
| **BUG-005** | Ausência botão desbloqueio na listagem web | Média | Template só tinha "Editar/Excluir"; endpoint existia só na API | Botão condicional com POST CSRF |

> Detalhes completos: [`04-bugs-e-relatorios/BUGS_REPORTADOS.md`](04-bugs-e-relatorios/BUGS_REPORTADOS.md)

---

## Instalação e Execução Completa

### Pré-requisitos Globais

| Ferramenta | Versão Mínima | Instalação |
|------------|---------------|------------|
| **Java** | 21 | `sudo apt install openjdk-21-jdk` / [Adoptium](https://adoptium.net/) |
| **Maven** | 3.9+ | Wrapper incluído (`./mvnw`) |
| **PostgreSQL** | 16 | `docker run -d -p 5432:5432 -e POSTGRES_DB=accessguard -e POSTGRES_USER=ag -e POSTGRES_PASSWORD=ag postgres:16` |
| **Node.js** | 18+ | [nodejs.org](https://nodejs.org/) |
| **Newman + Reporter** | Latest | `npm install -g newman newman-reporter-htmlextra` |
| **Python** | 3.11+ | `sudo apt install python3.11 python3.11-venv` |
| **Playwright** | Latest | `playwright install chromium` (após `pip install`) |

---

### 1. Subir o AccessGuard (Backend)

```bash
# Clonar o projeto AccessGuard (repositório separado - não incluso neste portfolio)
git clone <url-do-accessguard>
cd accessguard

# Configurar banco (application.yml ou application-local.yml)
# spring.datasource.url=jdbc:postgresql://localhost:5432/accessguard
# spring.datasource.username=ag
# spring.datasource.password=ag

# Compilar e rodar
./mvnw spring-boot:run
# Aplicação disponível em http://localhost:8080
# Usuários padrão (DataInitializer):
#   admin@accessguard.com   / Admin@123   (ADMIN)
#   auditor@accessguard.com / Auditor@123 (AUDITOR)
#   colab@accessguard.com   / Colab@123   (COLABORADOR)
```

---

### 2. Executar Testes Unitários / Integração (Camada 1)

```bash
cd accessguard
./mvnw test
# Relatório JaCoCo: target/site/jacoco/index.html
```

---

### 3. Executar Testes Manuais (Camada 2)

```bash
# Consultar: 01-testes-manuais-e-plano/README.md
# Executar 10 cenários (CT-MAN-001 a CT-MAN-010) via navegador em http://localhost:8080
```

---

### 4. Executar Testes API REST — Postman/Newman (Camada 3)

```bash
cd 02-testes-api-postman

# Opção 1: Runner customizado (recomendado - rejeita cookies automaticamente)
node run-newman.js -r cli,htmlextra --reporter-htmlextra-export relatorio-newman.html

# Opção 2: CLI direta com cookie-jar vazio
echo '{"cookies":[]}' > empty-cookiejar.json
newman run AccessGuard_Postman_Collection.json \
  -e AccessGuard_Environment.json \
  --cookie-jar empty-cookiejar.json \
  -r cli,htmlextra \
  --reporter-htmlextra-export relatorio-newman.html

# Abrir relatório
xdg-open relatorio-newman.html  # Linux
open relatorio-newman.html       # macOS
start relatorio-newman.html      # Windows
```

**Validação de sucesso**: 20 requests • 60 assertions • 0 falhas • 14 testes passando

---

### 5. Executar Automação Web E2E — Pytest + Playwright (Camada 4)

```bash
cd 03-automacao-e2e

# 1. Criar e ativar ambiente virtual
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# 2. Instalar dependências
pip install -r requirements.txt
playwright install chromium

# 3. Executar todos os testes (headless, com relatório HTML)
pytest -v --html=relatorio_e2e.html --self-contained-html

# 4. Executar teste específico
pytest tests/test_brute_force.py -v --html=relatorio_e2e.html --self-contained-html

# 5. Modo headed (ver navegador)
HEADLESS=false pytest tests/ -v

# Abrir relatório
xdg-open relatorio_e2e.html  # Linux
open relatorio_e2e.html       # macOS
start relatorio_e2e.html      # Windows
```

**Validação de sucesso**: 6 testes passando • 0 falhas • relatório HTML auto-contido gerado

---

## Tecnologias e Ferramentas

| Categoria | Stack |
|-----------|-------|
| **Backend (SUT)** | Spring Boot 3.3.2, Java 21, Spring Security 6, Spring Data JPA, PostgreSQL 16, Thymeleaf |
| **Testes Unit/Int** | JUnit 5, MockMvc, Mockito, AssertJ, Testcontainers, JaCoCo |
| **Testes API** | Postman Collection v2.1, Newman CLI, newman-reporter-htmlextra, Custom CookieJar (RejectStore) |
| **Testes E2E** | Pytest 8, Playwright Python, Pytest-HTML, Page Object Model, data-testid selectors |
| **Documentação** | Markdown, Mermaid (diagramas), HTML Reports |
| **CI/CD Ready** | GitHub Actions / GitLab CI compatible (todas suítes headless, idempotentes) |

---

## Autor

**Igor** — Portfólio de QA demonstrando competências em:
- Estratégia de testes em camadas (Pirâmide / Diamante)
- Modelagem de testes caixa-preta (Tabela Decisão, Transição Estados, Valor Limite)
- Automação API REST (Postman/Newman com isolamento de cookies JWT)
- Automação Web E2E (Playwright + Pytest com POM estrito e isolamento de contexto)
- Relatórios de bugs formais e relatórios de execução consolidados
- Boas práticas: idempotência, isolamento, seletores estáveis, CI/CD readiness

---

## Licença

Este portfólio é para fins demonstrativos e educacionais. O código do sistema AccessGuard (SUT) reside em repositório separado.