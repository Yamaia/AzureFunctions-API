# ⚡ Serverless Azure — DIO Trilha .NET

Aplicação **Serverless** completa construída com **Azure Functions** (Python v2), cobrindo os 4 principais tipos de trigger da plataforma.

---

## 🗂️ Estrutura do Projeto

```
serverless-azure/
├── function_app.py              # Todas as Functions (modelo v2 — arquivo único)
├── host.json                    # Configurações globais do runtime
├── local.settings.json          # Variáveis de ambiente locais (não commitar!)
├── requirements.txt             # Dependências Python
├── .gitignore
├── tests/
│   └── test_functions.py        # Testes unitários (8 casos)
└── .github/
    └── workflows/
        └── deploy.yml           # CI/CD → GitHub Actions → Azure
```

---

## ⚡ Triggers Implementados

| Trigger       | Função               | Quando é acionado                              |
|---------------|----------------------|------------------------------------------------|
| **HTTP**      | `produtos_handler`   | Requisição REST (GET / POST)                   |
| **HTTP**      | `produto_por_id`     | Requisição REST com ID (GET / PUT / DELETE)    |
| **Queue**     | `processar_pedido`   | Mensagem inserida na fila `pedidos-queue`      |
| **Timer**     | `relatorio_diario`   | Todo dia às 08:00 UTC (cron: `0 0 8 * * *`)   |
| **Blob**      | `processar_arquivo`  | Upload no container `uploads` do Storage       |

---

## 🚀 Rodando Localmente

### Pré-requisitos
- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (emulador de Storage local)

### Passos

```bash
# 1. Clonar e instalar dependências
git clone https://github.com/SEU_USUARIO/serverless-azure
cd serverless-azure
pip install -r requirements.txt

# 2. Iniciar o emulador de storage (em outro terminal)
azurite --silent --location /tmp/azurite

# 3. Iniciar as Functions
func start
```

Endpoints disponíveis em `http://localhost:7071/api/`:

```
GET    /api/produtos
POST   /api/produtos
GET    /api/produtos/{id}
PUT    /api/produtos/{id}
DELETE /api/produtos/{id}
```

### Rodar os Testes

```bash
pip install pytest
pytest tests/ -v
```

---

## ☁️ Deploy no Azure

### 1 — Criar os recursos

```bash
# Grupo de recursos
az group create --name serverless-rg --location brazilsouth

# Storage Account (obrigatório para Functions)
az storage account create \
  --name serverlessstoragedio \
  --resource-group serverless-rg \
  --location brazilsouth \
  --sku Standard_LRS

# Function App Python 3.11
az functionapp create \
  --resource-group serverless-rg \
  --consumption-plan-location brazilsouth \
  --runtime python \
  --runtime-version 3.11 \
  --functions-version 4 \
  --name serverless-azure-dio \
  --storage-account serverlessstoragedio \
  --os-type linux
```

### 2 — Configurar variáveis de ambiente

```bash
az functionapp config appsettings set \
  --name serverless-azure-dio \
  --resource-group serverless-rg \
  --settings \
    COSMOS_DB_CONNECTION="<sua_connection_string>" \
    COSMOS_DB_NAME="serverless_db" \
    APPINSIGHTS_INSTRUMENTATIONKEY="<sua_key>"
```

### 3 — Deploy via Azure CLI

```bash
func azure functionapp publish serverless-azure-dio
```

### 4 — Deploy via GitHub Actions (CI/CD automático)

1. No portal Azure → sua Function App → **Get publish profile** → copie o conteúdo
2. No GitHub → **Settings → Secrets → Actions** → crie `AZURE_FUNCTIONAPP_PUBLISH_PROFILE`
3. Todo push na branch `main` dispara o deploy automaticamente 🚀

---

## 🏗️ Arquitetura

```
                    ┌─────────────────────────────────────────┐
                    │           Azure Functions (Python)       │
                    │                                          │
  HTTP Request ────►│  HttpTrigger  → produtos_handler         │
                    │               → produto_por_id           │
                    │                                          │
  Queue Message ───►│  QueueTrigger → processar_pedido         │──► Cosmos DB
                    │                                          │
  Cron (08:00) ────►│  TimerTrigger → relatorio_diario         │──► Blob Storage
                    │                                          │
  File Upload ─────►│  BlobTrigger  → processar_arquivo        │
                    └──────────────┬──────────────────────────┘
                                   │
                          Application Insights
                          (monitoramento e logs)
```

---

## 🔧 Tecnologias

| Camada            | Tecnologia                           |
|-------------------|--------------------------------------|
| Runtime           | Azure Functions v4 (Python 3.11)     |
| HTTP Triggers     | azure-functions SDK                  |
| Storage / Queues  | Azure Blob & Queue Storage           |
| Banco de Dados    | Azure Cosmos DB                      |
| Monitoramento     | Application Insights                 |
| CI/CD             | GitHub Actions                       |
| Testes            | pytest                               |
