# FIAP Secure Systems — Analisador de Diagramas Arquiteturais

MVP de sistema back-end que recebe diagramas de arquitetura de software (imagem ou PDF),
aplica análise automática com IA (GPT-4o Vision) e gera relatórios técnicos estruturados.

---

## Problema

Empresas com sistemas distribuídos possuem dezenas de diagramas arquiteturais analisados manualmente,
o que demanda especialistas, consome tempo e não escala. Esta solução automatiza a análise via IA.

---

## Arquitetura Proposta

```
Cliente
  │
  ▼
┌─────────────────┐
│   API Gateway   │  :8000  ─── Roteia e valida requisições
└────────┬────────┘
         │ REST
    ┌────┴─────┐
    │          │
    ▼          ▼
┌──────────┐  ┌──────────────┐
│  Upload  │  │   Reports    │
│ Service  │  │   Service    │
│  :8001   │  │   :8003      │
│ (PG:5433)│  │  (PG:5434)   │
└────┬─────┘  └──────────────┘
     │                ▲
     │ RabbitMQ       │ RabbitMQ
     │ diagrams.      │ diagrams.
     │ pending        │ analyzed
     ▼                │
┌──────────────────────┐
│  Processing Service  │
│  (Worker assíncrono) │
│  GPT-4o Vision API   │
└──────────────────────┘
```

### Serviços

| Serviço             | Porta | Banco       | Responsabilidade                          |
|---------------------|-------|-------------|-------------------------------------------|
| API Gateway         | 8000  | —           | Roteamento, validação de entrada          |
| Upload Service      | 8001  | PostgreSQL  | Upload, persistência, orquestração        |
| Processing Service  | —     | —           | Consumo de fila, análise com IA           |
| Reports Service     | 8003  | PostgreSQL  | Armazenamento e consulta de relatórios    |

### Padrão Arquitetural

Cada serviço segue **Arquitetura Hexagonal (Ports & Adapters)**:

```
interfaces/http/    ← Adaptadores de entrada (HTTP)
domain/             ← Entidades e portas (interfaces)
application/        ← Casos de uso (regras de negócio)
infrastructure/     ← Adaptadores de saída (DB, MQ, IA)
```

---

## Fluxo da Solução

```
1. POST /api/v1/diagrams  (multipart/form-data)
        │
        ▼
2. Upload Service salva arquivo + cria registro (status: RECEIVED)
        │
        ▼
3. Mensagem publicada em diagrams.pending (RabbitMQ)
        │
        ▼
4. Processing Service consome mensagem → status: PROCESSING
        │
        ▼
5. GPT-4o Vision analisa imagem/PDF
        │
        ▼
6. Resultado publicado em diagrams.analyzed → status: ANALYZED
        │
        ▼
7. Reports Service persiste o relatório
        │
        ▼
8. GET /api/v1/diagrams/{id}/status  →  "ANALYZED"
9. GET /api/v1/diagrams/{id}/report  →  JSON com relatório completo
```

### Status possíveis

| Status       | Descrição                                |
|--------------|------------------------------------------|
| RECEIVED     | Arquivo recebido e enfileirado           |
| PROCESSING   | IA está analisando o diagrama            |
| ANALYZED     | Análise concluída, relatório disponível  |
| ERROR        | Falha no processamento                   |

---

## Pipeline de IA

### Abordagem escolhida

**LLM multimodal (Azure OpenAI (GPT-4o)) com prompt engineering estruturado e guardrails.**

**Justificativa:** GPT-4o possui visão computacional nativa, compreende diagramas arquiteturais
complexos e gera análises ricas sem necessidade de treinamento adicional.
O uso de LLM é superior a CV clássico para este domínio por entender semântica (ex: "este
componente é um API Gateway") e não apenas formas visuais.

### Guardrails implementados

| Guardrail                        | Implementação                                              |
|----------------------------------|------------------------------------------------------------|
| Controle de entrada              | Validação de tipo MIME e tamanho (max 20MB) no Gateway     |
| Restrição de formato de saída    | System prompt exige JSON estrito, sem markdown extra       |
| Extração robusta de JSON         | Regex para extrair bloco JSON mesmo com texto extra        |
| Validação de valores enuméticos  | Severidade/prioridade inválidas substituídas por MEDIUM    |
| Limite de itens                  | Max 15 componentes, 10 riscos, 10 recomendações            |
| Detecção de não-diagrama         | Prompt instrui retornar lista vazia se não for diagrama    |
| Tratamento de falha da IA        | Exceções capturam e atualizam status para ERROR            |

### Limitações do modelo

- Pode não detectar componentes em diagramas muito densos ou com baixa resolução.
- Não tem memória entre análises — cada diagrama é analisado de forma independente.
- Alucinações são mitigadas pelos guardrails mas não eliminadas completamente.
- PDFs com múltiplas páginas: apenas a primeira é analisada no MVP.

---

## Segurança

### Requisitos adotados

1. **Validação de entrada**: tipo MIME, extensão e tamanho validados no API Gateway antes de processar.
2. **Entradas não confiáveis**: arquivos não são executados, apenas lidos como bytes. PDFs convertidos via PyMuPDF (sandboxado).
3. **Uso controlado da IA**: escopo restrito por system prompt; respostas validadas por schema antes de persistir.
4. **Falhas da IA**: exceções capturadas, status atualizado para ERROR com mensagem, sem propagação de dados inválidos.
5. **Comunicação entre serviços**: serviços internos não expostos externamente (apenas API Gateway na porta 8000); comunicação via rede Docker interna.
6. **Secrets**: `AZURE_OPENAI_API_KEY` apenas via variável de ambiente, nunca em código ou imagem Docker.

### Riscos e limitações identificados

| Risco                              | Mitigação                                                      |
|------------------------------------|----------------------------------------------------------------|
| Injeção via conteúdo do diagrama   | IA não executa código; output é JSON validado                  |
| Exposição de chave de API          | Somente via env var; `.env` no `.gitignore`                    |
| Denial of Service via upload       | Limite de 20MB; fila com prefetch=1 (backpressure)            |
| PDF malicioso                      | PyMuPDF roda sem JS; limite de renderização por DPI            |
| Dados sensíveis nos diagramas      | MVP não implementa autenticação (ponto de melhoria futuro)     |

---

## Instruções de execução

### Pré-requisitos

- Docker e Docker Compose instalados
- Recurso Azure OpenAI criado no portal Azure (com deployment do GPT-4o)

### 1. Configure as variáveis de ambiente

```bash
cp .env.example .env
# Edite .env e adicione sua AZURE_OPENAI_API_KEY
```

### 2. Suba o sistema completo

```bash
docker compose up --build
```

### 3. Verifique os serviços

```bash
curl http://localhost:8000/health
```

### 4. Use a API

**Upload de um diagrama:**
```bash
curl -X POST http://localhost:8000/api/v1/diagrams \
  -F "file=@/caminho/para/diagrama.png"
```

Resposta:
```json
{
  "analysis_id": "550e8400-e29b-41d4-a716-446655440000",
  "filename": "diagrama.png",
  "status": "RECEIVED",
  "message": "Diagrama recebido e enfileirado para análise."
}
```

**Consultar status:**
```bash
curl http://localhost:8000/api/v1/diagrams/{analysis_id}/status
```

**Obter relatório:**
```bash
curl http://localhost:8000/api/v1/diagrams/{analysis_id}/report
```

Resposta:
```json
{
  "report_id": "...",
  "analysis_id": "...",
  "summary": "Sistema composto por API Gateway, 3 microsserviços...",
  "components": [
    {"name": "API Gateway", "type": "Gateway", "description": "Ponto de entrada REST"}
  ],
  "risks": [
    {
      "severity": "HIGH",
      "title": "Single Point of Failure",
      "description": "API Gateway sem redundância configurada",
      "affected_components": ["API Gateway"]
    }
  ],
  "recommendations": [
    {
      "priority": "HIGH",
      "title": "Configurar HA no API Gateway",
      "description": "Implementar múltiplas instâncias com load balancer"
    }
  ],
  "generated_at": "2026-05-16T10:30:00"
}
```

### 5. Interfaces de monitoramento

- **RabbitMQ Management**: http://localhost:15672 (guest/guest)
- **API Docs**: http://localhost:8000/docs

---

## Executar testes localmente

```bash
# Upload Service
cd upload-service
pip install -r requirements.txt pytest pytest-asyncio
pytest tests/ -v

# Processing Service
cd processing-service
pip install aio-pika pydantic pytest pytest-asyncio anthropic
pytest tests/ -v

# Reports Service
cd reports-service
pip install -r requirements.txt pytest pytest-asyncio
pytest tests/ -v
```

---

## Integração com Azure

O sistema foi projetado para rodar localmente via Docker Compose e escalar para Azure em produção, sem alteração de código.

### Serviços Azure utilizados

| Serviço | Função na solução | Substitui |
|---|---|---|
| **Azure OpenAI (GPT-4o Vision)** | Análise de diagramas com IA multimodal | — |
| **Azure Key Vault** | Armazenamento seguro de segredos (chaves, senhas) | Variáveis de ambiente |
| **Managed Identity** | Autenticação no Key Vault sem credenciais no código | AZURE_CLIENT_ID/SECRET |
| **Azure Blob Storage** | Armazenamento escalável dos diagramas enviados | Volume Docker local |
| **Azure Service Bus** | Mensageria gerenciada em produção | RabbitMQ |

### Azure Key Vault — como funciona

```
Desenvolvimento local:
  .env → variáveis de ambiente → serviços

Produção no Azure:
  Managed Identity → Key Vault → segredos → serviços
  (nenhuma credencial no código ou em variáveis de ambiente)
```

Segredos cadastrados no Key Vault em produção:
- `openai-api-key` — chave da API OpenAI
- `rabbitmq-url` — URL com credenciais do broker
- `upload-database-url` — connection string do banco de upload
- `reports-database-url` — connection string do banco de relatórios

### Managed Identity

Em produção, os serviços rodam em Azure Container Apps ou AKS com Managed Identity habilitada. O `DefaultAzureCredential` do SDK Azure tenta autenticar nesta ordem:

1. **Managed Identity** (produção — sem segredos expostos)
2. **Azure CLI** (`az login` — desenvolvimento local)
3. **Variáveis de ambiente** (CI/CD pipelines)

### Para habilitar Azure em produção

```bash
# 1. Definir a URL do Key Vault no ambiente
AZURE_KEYVAULT_URL=https://seu-keyvault.vault.azure.net/

# 2. Definir a connection string do Blob Storage
AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;...

# 3. Cadastrar os segredos no Key Vault
az keyvault secret set --vault-name seu-keyvault --name openai-api-key --value "sk-..."
az keyvault secret set --vault-name seu-keyvault --name rabbitmq-url --value "amqp://..."
```

---

## Tecnologias

| Camada         | Tecnologia                    |
|----------------|-------------------------------|
| API            | Python 3.11, FastAPI          |
| IA             | Azure OpenAI GPT-4o Vision    |
| Secrets        | Azure Key Vault + Managed Identity |
| File Storage   | Azure Blob Storage / Volume Docker |
| Mensageria     | RabbitMQ + aio-pika           |
| Banco de Dados | PostgreSQL + SQLAlchemy       |
| PDF → Imagem   | PyMuPDF                       |
| Infra          | Docker, Docker Compose        |
| CI/CD          | GitHub Actions                |

---

## Estrutura do repositório

```
hackaton-fiap/
├── docker-compose.yml
├── .env.example
├── .github/workflows/ci-cd.yml
├── api-gateway/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/main.py
├── upload-service/        # Hexagonal Architecture
│   ├── app/domain/        # Entidades + Portas
│   ├── app/application/   # Casos de Uso
│   ├── app/infrastructure/# DB + Mensageria
│   ├── app/interfaces/    # HTTP Routes
│   └── tests/
├── processing-service/    # Worker assíncrono
│   ├── app/domain/
│   ├── app/application/
│   ├── app/infrastructure/# Azure OpenAI (GPT-4o) + RabbitMQ
│   └── tests/
└── reports-service/       # Hexagonal Architecture
    ├── app/domain/
    ├── app/application/
    ├── app/infrastructure/
    ├── app/interfaces/
    └── tests/
```
