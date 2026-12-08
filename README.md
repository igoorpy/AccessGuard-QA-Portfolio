# AccessGuard-QA-Portfolio

Portfólio de Qualidade de Software demonstrando uma estratégia completa de testes em camadas aplicada ao [**AccessGuard**](https://github.com/igoorpy/AccessGuard) — sistema corporativo de IAM (Identity & Access Management) com RBAC, proteção contra força bruta e trilha de auditoria.

---

## Visão Geral da Arquitetura de Testes

- **Estratégia em Camadas:** Base sólida de testes unitários e de integração no backend (JUnit 5 + MockMvc), validação de contratos e permissões na camada de API REST (Postman + Newman) e cobertura das jornadas críticas na interface Web (Playwright + Pytest).
- **Rastreabilidade de Ponta a Ponta:** 4 riscos mapeados (`RSK-01` a `RSK-04`) → modelagem caixa-preta (Tabela de Decisão RBAC, Transição de Estados e Análise de Valor Limite) → casos de teste manuais e automatizados.
- **Automação Confiável:** Isolamento de cookies (`JSESSIONID`) para testes JWT *stateless*, massa de dados dinâmica com timestamps para idempotência, isolamento de `BrowserContext` por teste e seletores resilientes baseados em `data-testid`.

---

## Demonstrativos das Suítes Automatizadas

### 1. Automação Web End-to-End (Playwright + Pytest + Page Object Model)
![Automação E2E Playwright](assets/01-automacao-e2e-playwright.gif)

### 2. Automação de API REST (Postman + Newman CLI)
![Automação API Newman](assets/02-automacao-api-newman.gif)

### 3. Relatórios Visuais de Execução (HTML)
![Relatórios de Execução](assets/03-relatorios-execucao.gif)

---

## Árvore de Diretórios

```text
AccessGuard-QA-Portfolio/
├── 01-testes-manuais-e-plano/
│   └── README.md                             # Plano de testes, riscos, modelagem e 10 casos manuais
├── 02-testes-api-postman/
│   ├── AccessGuard_Postman_Collection.json   # Collection v2.1 (14 casos de teste)
│   ├── AccessGuard_Environment.json          # Variáveis de ambiente
│   ├── run-newman.js                         # Runner customizado com isolamento de cookies (RejectStore)
│   ├── relatorio-newman.html                 # Relatório HTML gerado pelo Newman
│   └── README.md                             # Documentação da suíte API
├── 03-automacao-e2e/
│   ├── requirements.txt                      # Dependências Python
│   ├── pytest.ini                            # Configuração Pytest e geração de relatório HTML
│   ├── conftest.py                           # Fixtures (browser → context → page isolado)
│   ├── pages/                                # Camada Page Objects (POM)
│   │   ├── base_page.py
│   │   ├── login_page.py
│   │   ├── dashboard_page.py
│   │   ├── usuarios_page.py
│   │   └── auditoria_page.py
│   ├── tests/
│   │   ├── test_login.py                     # CT-E2E-001, CT-E2E-002
│   │   ├── test_rbac.py                      # CT-E2E-003 (bloqueio de menus e rota 403)
│   │   ├── test_brute_force.py               # CT-E2E-004 (fluxo completo de bloqueio e desbloqueio)
│   │   └── test_auditoria.py                 # CT-E2E-005 (filtros de auditoria e logout CSRF)
│   ├── relatorio_e2e.html                    # Relatório HTML autocontido
│   └── README.md                             # Documentação da suíte E2E
├── 04-bugs-e-relatorios/
│   ├── BUGS_REPORTADOS.md                    # 5 defeitos documentados formalmente
│   └── RELATORIO_CONCLUSAO_TESTES.md         # Relatório consolidado e lições técnicas
├── assets/                                   # GIFs demonstrativos das execuções
└── README.md                                 # Documentação principal do portfólio
```

---

## Métricas Consolidadas de Testes

| Camada | Ferramenta | Casos | Asserções | Status | Tempo Aprox. |
|--------|------------|:-----:|:---------:|:------:|:------------:|
| **Backend Unit/Integration** | JUnit 5 + MockMvc | 37 | ~180 | ✅ 100% | ~45s |
| **Manuais (Caixa-Preta)** | Execução Exploratória & Roteiro | 10 | — | ✅ 100% | ~25 min |
| **API REST** | Postman + Newman CLI | 14 | 60 | ✅ 100% | ~12s |
| **Web E2E** | Pytest + Playwright (POM) | 6 | ~45 | ✅ 100% | ~35s |
| **TOTAL** | — | **67** | **~285** | **✅ 100%** | — |

---

## Resumo dos 5 Bugs Documentados

| ID | Título | Severidade | Causa Raiz | Status / Resolução |
|----|--------|:----------:|------------|--------------------|
| **BUG-001** | Falha CSRF no `/logout` (`403 Forbidden`) | Alta | Link `<a>` (`GET`) ao invés de formulário `POST` com `_csrf` | Corrigido (formulário `POST` com token CSRF) |
| **BUG-002** | `rawPassword cannot be null` ao editar usuário | Crítica | `passwordEncoder.encode(null)` chamado sem validar campo vazio | Corrigido (validação condicional no controller/service) |
| **BUG-003** | Erro de tipo nulo no PostgreSQL ao filtrar auditoria | Alta | Query JPA com parâmetros nulos sem tipagem explícita | Corrigido (filtros dinâmicos via `Specification`) |
| **BUG-004** | Duplicidade de `LOGIN_FALHA` na trilha de auditoria | Média | Evento registrado simultaneamente no Provider e no Listener | Corrigido (removido listener duplicado) |
| **BUG-005** | Ausência de botão de desbloqueio rápido na listagem web | Média | Template web exibe apenas "Editar/Excluir" na tabela | Documentado (contorno via edição de status ou API) |

> Detalhes completos, passos para reprodução e evidências: [`04-bugs-e-relatorios/BUGS_REPORTADOS.md`](04-bugs-e-relatorios/BUGS_REPORTADOS.md)

---

## Instalação e Execução Completa

### Pré-requisitos Globais

| Ferramenta | Versão Mínima | Instalação (Linux Mint / Ubuntu) |
|------------|:-------------:|----------------------------------|
| **Java** | 21 | `sudo apt install openjdk-21-jdk` |
| **Docker & Compose** | Latest | [docs.docker.com](https://docs.docker.com/) |
| **Node.js** | 18+ | [nodejs.org](https://nodejs.org/) |
| **Newman + Reporter** | Latest | `npm install -g newman newman-reporter-htmlextra` |
| **Python** | 3.11+ | `sudo apt install python3 python3-venv` |
| **Playwright** | Latest | `playwright install chromium` (após `pip install`) |

---

### 1. Subir o AccessGuard (Aplicação Alvo)

```bash
# Clonar o repositório da aplicação
git clone https://github.com/igoorpy/AccessGuard.git
cd AccessGuard

# Subir o banco de dados PostgreSQL via Docker Compose
docker compose up -d

# Iniciar a aplicação Spring Boot
./mvnw spring-boot:run
```

- **Interface Web:** `http://localhost:8080`
- **Swagger UI:** `http://localhost:8080/swagger-ui.html`
- **Credenciais padrão:** `admin@accessguard.com` / `Admin@123`, `auditor@accessguard.com` / `Auditor@123`, `colab@accessguard.com` / `Colab@123`

---

### 2. Executar Testes Backend (Camada 1)

```bash
cd AccessGuard
./mvnw clean test
```

---

### 3. Executar Testes Manuais (Camada 2)

Consultar o roteiro completo em [`01-testes-manuais-e-plano/README.md`](01-testes-manuais-e-plano/README.md) e executar os 10 cenários (`CT-MAN-001` a `CT-MAN-010`) via navegador em `http://localhost:8080`.

---

### 4. Executar Testes API REST — Postman/Newman (Camada 3)

```bash
cd AccessGuard-QA-Portfolio/02-testes-api-postman

# Executar via runner customizado (isola cookies JSESSIONID para validação JWT stateless)
node run-newman.js -r cli,htmlextra --reporter-htmlextra-export relatorio-newman.html

# Abrir relatório gerado
xdg-open relatorio-newman.html
```

---

### 5. Executar Automação Web E2E — Pytest + Playwright (Camada 4)

```bash
cd AccessGuard-QA-Portfolio/03-automacao-e2e

# 1. Criar e ativar ambiente virtual
python3 -m venv .venv
source .venv/bin/activate

# 2. Instalar dependências e navegador Chromium
pip install -r requirements.txt
playwright install chromium

# 3. Executar todos os testes em modo headless com relatório HTML
pytest -v --html=relatorio_e2e.html --self-contained-html

# 4. Opcional: executar acompanhando o navegador na tela
HEADLESS=false pytest -v

# Abrir relatório gerado
xdg-open relatorio_e2e.html
```

---

## Tecnologias e Ferramentas

| Categoria | Stack |
|-----------|-------|
| **Aplicação Alvo (SUT)** | Java 21, Spring Boot 3.3.2, Spring Security 6, Spring Data JPA, PostgreSQL 16, Flyway, Thymeleaf |
| **Testes Backend** | JUnit 5, Spring Security Test, MockMvc, AssertJ, H2 Database |
| **Testes API REST** | Postman Collection v2.1, Newman CLI, `newman-reporter-htmlextra`, Custom CookieJar (`RejectStore`) |
| **Testes Web E2E** | Python 3, Pytest, Playwright, `pytest-html`, Page Object Model (`data-testid`) |
| **Documentação** | Markdown, Relatórios HTML autocontidos |

---

## Autor

**Igor** — [@igoorpy](https://github.com/igoorpy)

---

## Licença

Este portfólio tem finalidade educacional e demonstrativa. O código-fonte da aplicação avaliada encontra-se no repositório [AccessGuard](https://github.com/igoorpy/AccessGuard).