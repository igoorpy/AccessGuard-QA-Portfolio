# AccessGuard API - Testes Automatizados (Postman/Newman)

Este diretório contém a suíte de testes automatizados da API REST do **AccessGuard** (Sistema IAM com RBAC, proteção contra força bruta e auditoria), executável via **Newman** (CLI do Postman).

---

## 📁 Estrutura

```
02-testes-api-postman/
├── AccessGuard_Postman_Collection.json   # Collection v2.1 com 14 testes
├── AccessGuard_Environment.json          # Variáveis de ambiente
├── run-newman.js                         # Runner customizado com CookieJar que rejeita cookies
├── relatorio-newman.html                 # Relatório HTML (gerado após execução)
└── README.md                             # Este arquivo
```

---

## 🧪 Casos de Teste (14 total)

### **01 - Autenticação & Segurança** (6 testes)
| ID | Endpoint | Descrição | Expectativa |
|----|----------|-----------|-------------|
| CT-API-001 | `POST /api/auth/login` | Login como ADMIN | 200, token JWT, salva `admin_token` e `jsessionid` |
| CT-API-002 | `POST /api/auth/login` | Login como AUDITOR | 200, token JWT, salva `auditor_token` |
| CT-API-003 | `POST /api/auth/login` | Login como COLABORADOR | 200, token JWT, salva `colab_token` |
| CT-API-004 | `POST /api/auth/login` | Senha inválida | 401, erro "credenciais inválidas" |
| CT-API-005 | `POST /api/auth/validate` | Token válido (ADMIN) | 200, retorna info do usuário |
| CT-API-006 | `GET /api/perfil` | Sem token Bearer | 401, erro "credenciais ausentes" |

### **02 - Controle de Acesso (RBAC)** (4 testes)
| ID | Endpoint | Descrição | Expectativa |
|----|----------|-----------|-------------|
| CT-API-007 | `GET /api/admin/usuarios` | Token COLABORADOR | 403 Forbidden |
| CT-API-008 | `GET /api/admin/usuarios` | Token AUDITOR | 403 Forbidden |
| CT-API-009 | `GET /api/auditoria` | Token COLABORADOR | 403 Forbidden |
| CT-API-010 | `GET /api/auditoria` | Token AUDITOR | 200, lista paginada de logs |

### **03 - Gestão de Usuários, Força Bruta e Auditoria** (4 testes)
| ID | Endpoint | Descrição | Expectativa |
|----|----------|-----------|-------------|
| CT-API-011 | `POST /api/admin/usuarios` | Criar usuário de teste (ADMIN) | 201, salva `created_user_id` |
| CT-API-012 | *Fluxo completo* | 3 falhas → bloqueio → desbloqueio → login ok | Ver abaixo |
| CT-API-013 | `GET /api/auditoria?size=100` | Validar eventos de auditoria (ADMIN) | 200, contém `LOGIN_FALHA`, `CONTA_BLOQUEADA`, `LOGIN_SUCESSO` |
| CT-API-014 | `DELETE /api/admin/usuarios/{id}` | Limpar usuário de teste (ADMIN) | 204, verificação 404 |

#### **CT-API-012 - Sub-testes do fluxo de força bruta:**
| Sub-teste | Ação | Expectativa |
|-----------|------|-------------|
| CT-API-012a | 1ª tentativa com senha errada | 401 |
| CT-API-012b | 2ª tentativa com senha errada | 401 |
| CT-API-012c | 3ª tentativa com senha errada (bloqueia) | 401 |
| CT-API-012d | Senha correta após bloqueio | 401 (conta bloqueada) |
| CT-API-012e | `POST /api/admin/usuarios/{id}/desbloquear` (ADMIN) | 200, status ATIVO, tentativas=0 |
| CT-API-012f | Login com senha correta após desbloqueio | 200, token JWT válido |

---

## ⚙️ Pré-requisitos

- **Node.js** ≥ 16
- **Newman** e **newman-reporter-htmlextra** instalados globalmente:
  ```bash
  npm install -g newman newman-reporter-htmlextra
  ```
- **API AccessGuard rodando** em `http://localhost:8080` (Spring Boot 3.3.2)
  - Usuários padrão criados pelo `DataInitializer`:
    - `admin@accessguard.com` / `Admin@123` (ADMIN)
    - `auditor@accessguard.com` / `Auditor@123` (AUDITOR)
    - `colab@accessguard.com` / `Colab@123` (COLABORADOR)

---

## ▶️ Como Executar

### Opção 1: Runner local customizado (recomendado - gera relatório htmlextra)
O script `run-newman.js` usa um `CookieJar` customizado (`RejectStore`) que **rejeita todos os cookies** automaticamente. Isso é necessário porque a API é stateless JWT, mas o Spring Security define cookies `JSESSIONID` que interferem nas requisições subsequentes quando gerenciados automaticamente pelo Newman.

```bash
cd 02-testes-api-postman
node run-newman.js -r cli,htmlextra --reporter-htmlextra-export relatorio-newman.html
```

### Opção 2: CLI direta (requer cookie-jar vazio)
Se preferir usar o `newman` CLI diretamente, forneça um cookie-jar vazio:
```bash
cd 02-testes-api-postman
echo '{"cookies":[]}' > empty-cookiejar.json
newman run AccessGuard_Postman_Collection.json \
  -e AccessGuard_Environment.json \
  --cookie-jar empty-cookiejar.json \
  -r cli,htmlextra \
  --reporter-htmlextra-export relatorio-newman.html
```

### Opção 3: Via Postman Desktop
1. Importe `AccessGuard_Postman_Collection.json` e `AccessGuard_Environment.json`
2. Selecione o environment "AccessGuard Environment"
3. Execute a collection (Runner)

---

## 🔧 Detalhes Técnicos

### Autenticação
- **JWT Bearer Token** no header `Authorization: Bearer <token>`
- Tokens obtidos via `POST /api/auth/login` e salvos no environment
- Tokens têm expiração configurada (padrão ~30 min)

### Cookies / Sessão
- O Spring Security cria `JSESSIONID` no login (cookie HttpOnly)
- A API **exige** o `JSESSIONID` nas operações de escrita em `/api/admin/usuarios` (POST, DELETE, desbloquear)
- O `JSESSIONID` é extraído do header `Set-Cookie` do login (CT-API-001) e injetado via header `Cookie` nos testes que precisam
- O `CookieJar` customizado (`RejectStore`) impede que o Newman gerencie cookies automaticamente, evitando conflitos

### Variáveis de Ambiente
| Variável | Origem | Uso |
|----------|--------|-----|
| `base_url` | Environment fixo | `http://localhost:8080` |
| `admin_token` | CT-API-001 | Autenticação ADMIN |
| `auditor_token` | CT-API-002 | Autenticação AUDITOR |
| `colab_token` | CT-API-003 | Autenticação COLABORADOR |
| `jsessionid` | CT-API-001 (Set-Cookie) | Header Cookie para mutações admin |
| `test_user_email` | CT-API-011 (prerequest) | Email único por execução (`teste.api.{timestamp}@...`) |
| `test_user_password` | CT-API-011 (prerequest) | `Teste@123` |
| `test_user_name` | CT-API-011 (prerequest) | `Usuario Teste API` |
| `created_user_id` | CT-API-011 (test) | ID do usuário criado para CT-API-012e, CT-API-014 |

### Proteção Contra Força Bruta
- 3 tentativas de login falhas → conta fica `BLOQUEADA`
- Evento `CONTA_BLOQUEADA` auditado
- Desbloqueio apenas por ADMIN via `POST /api/admin/usuarios/{id}/desbloquear`
- Contador `tentativasFalha` zerado no desbloqueio

### Auditoria
- Eventos registrados: `LOGIN_SUCESSO`, `LOGIN_FALHA`, `CONTA_BLOQUEADA`, `CONTA_DESBLOQUEADA`, `USUARIO_INEXISTENTE`
- Endpoint `GET /api/auditoria` com paginação (parâmetros `page`, `size`)
- Acesso restrito: ADMIN e AUDITOR (403 para COLABORADOR)

---

## 📊 Relatório HTML

Após execução, o arquivo `relatorio-newman.html` contém:
- Resumo de execução (passed/failed)
- Detalhes de cada request/response
- Assertions validadas
- Tempo de resposta
- Gráficos de performance

Abrir no navegador:
```bash
xdg-open relatorio-newman.html  # Linux
open relatorio-newman.html       # macOS
start relatorio-newman.html      # Windows
```

---

## ✅ Validação de Sucesso

Execução completa deve resultar em:
- **20 requests** executados
- **60 assertions** validadas
- **0 falhas**
- Todos os 14 testes passando

---

## 🐛 Troubleshooting

| Problema | Causa | Solução |
|----------|-------|---------|
| `401` em CT-API-011 | Token expirado | Re-executar CT-API-001 (login ADMIN) |
| `400` em CT-API-011 | Email já existe | Collection usa timestamp único por run |
| HTML em vez de JSON | Cookie JSESSIONID enviado | Usar `run-newman.js` (RejectStore) ou `--cookie-jar empty-cookiejar.json` |
| `created_user_id` vazio | CT-API-011 falhou | Verificar se ADMIN token e JSESSIONID válidos |
| Eventos não encontrados em CT-API-013 | Paginação padrão (size=20) | URL usa `?size=100` para capturar todos |

---

## 📝 Notas de Implementação

- **Collection v2.1** (schema Postman)
- **Prerequest scripts** para gerar email único e remover Cookie header indesejado
- **Test scripts** com `pm.test()` e `pm.expect()` (ChaiJS)
- **Dynamic variables** via `pm.environment.set/get()`
- **Custom CookieJar** (`RejectStore` extends `MemoryCookieStore`) para desabilitar gerenciamento automático de cookies
- **JSESSIONID** extraído manualmente do `Set-Cookie` header e injetado onde necessário
- **Runner local** (`run-newman.js`) carrega módulos do newman global e executa com CookieJar customizado