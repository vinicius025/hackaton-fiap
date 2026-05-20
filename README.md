# Hackathon FIAP PosTech — Analisador de Diagramas com IA

Sistema que recebe um diagrama de arquitetura (imagem ou PDF) e usa o GPT-4o para gerar um relatório técnico automático com componentes, riscos e recomendações.

Projeto desenvolvido para o Hackathon integrado dos cursos **12SOAT + 6IADT** da FIAP PosTech.

---

## Como funciona

1. Você envia um diagrama via API
2. O sistema salva o arquivo e coloca na fila
3. A IA analisa o diagrama
4. O relatório fica disponível para consulta

```
upload-service (8001)  →  RabbitMQ  →  processing-service  →  reports-service (8003)
```

---

## Tecnologias usadas

- Python 3.11 + FastAPI
- GPT-4o Vision (OpenAI)
- RabbitMQ
- PostgreSQL
- Docker + Docker Compose
- GitHub Actions (CI/CD)

---

## Estrutura do projeto

```
hackaton-fiap/
├── docker-compose.yml
├── .env.example
├── .github/workflows/ci-cd.yml
├── diagrama_solucao.png
├── upload-service/
│   ├── main.py
│   ├── models.py
│   ├── service.py
│   ├── publisher.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── tests/
├── processing-service/
│   ├── main.py
│   ├── analyzer.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── tests/
└── reports-service/
    ├── main.py
    ├── models.py
    ├── consumer.py
    ├── Dockerfile
    ├── requirements.txt
    └── tests/
```

---

## Como rodar

### Pré-requisitos

- Docker instalado
- Chave da API OpenAI

### 1. Configure o .env

```bash
cp .env.example .env
# Edite o .env e adicione sua OPENAI_API_KEY
```

### 2. Suba tudo

```bash
docker compose up --build
```

Aguarde aparecer nos logs:
```
upload-service     | Application startup complete.
reports-service    | Application startup complete.
processing-service | Aguardando mensagens...
```

### 3. Envie um diagrama

```bash
curl.exe -X POST http://localhost:8001/uploads -F "file=@diagrama.png"
```

Resposta:
```json
{
  "analysis_id": "abc-123",
  "filename": "diagrama.png",
  "status": "RECEIVED",
  "mensagem": "Diagrama recebido e enfileirado para análise."
}
```

### 4. Consulte o status

```bash
curl.exe http://localhost:8001/uploads/abc-123/status
```

O status vai mudar de `RECEIVED` → `PROCESSING` → `ANALYZED`.

### 5. Busque o relatório

```bash
curl.exe http://localhost:8003/reports/abc-123
```

Resposta:
```json
{
  "analysis_id": "abc-123",
  "resumo": "Sistema composto por API Gateway e microsserviços...",
  "componentes": [
    { "nome": "API Gateway", "tipo": "Gateway", "descricao": "Ponto de entrada da aplicação" }
  ],
  "riscos": [
    { "severidade": "ALTO", "titulo": "Ponto único de falha", "descricao": "..." }
  ],
  "recomendacoes": [
    { "prioridade": "ALTA", "titulo": "Adicionar redundância", "descricao": "..." }
  ]
}
```

### Parar o sistema

```bash
docker compose down
```

### Limpar banco e recomeçar do zero

```bash
docker compose down -v
```

---

## Rodar os testes

```bash
cd upload-service && pip install -r requirements.txt pytest && pytest tests/ -v
cd processing-service && pip install -r requirements.txt pytest && pytest tests/ -v
cd reports-service && pip install -r requirements.txt pytest && pytest tests/ -v
```

---

## Painel do RabbitMQ

Com o sistema rodando, acesse: http://localhost:15672  
Usuário: `guest` | Senha: `guest`

---

## Arquitetura da solução

![Diagrama](diagrama_solucao.png)

### Os 3 microsserviços

| Serviço | Porta | Banco | O que faz |
|---|---|---|---|
| upload-service | 8001 | PostgreSQL (upload-db) | Recebe o arquivo, salva no disco e publica na fila |
| processing-service | — | — | Worker que consome a fila, chama a IA e envia o resultado |
| reports-service | 8003 | PostgreSQL (reports-db) | Salva e serve os relatórios gerados |

### Status do processamento

| Status | Significado |
|---|---|
| RECEIVED | Arquivo recebido e na fila |
| PROCESSING | IA está analisando |
| ANALYZED | Relatório pronto |
| ERROR | Algo deu errado |

---

## Como a IA funciona

O `processing-service` converte a imagem para base64 e envia para o GPT-4o Vision com um prompt que pede especificamente:

- Resumo da arquitetura
- Lista de componentes (nome, tipo, descrição)
- Riscos (severidade: ALTO, MEDIO, BAIXO)
- Recomendações (prioridade: ALTA, MEDIA, BAIXA)

A resposta é validada para garantir que é um JSON válido antes de salvar.

---

## Segurança

- **Validação de entrada**: só aceita PNG, JPG, WEBP e PDF com no máximo 20MB
- **Chave da API**: fica só no `.env`, que está no `.gitignore` e nunca vai para o repositório
- **Nomes de arquivo**: o sistema usa UUID gerado internamente, não o nome original do arquivo
- **Erros da IA**: se a IA retornar algo inválido, o sistema marca como ERROR e registra a mensagem
- **Rede interna**: o processing-service não tem porta pública, só se comunica internamente
- **Guardrails**: o prompt instrui a IA a não inventar componentes e a responder só em JSON

### Riscos conhecidos

- Sem autenticação nas rotas (melhoria futura)
- Sem HTTPS (adequado para ambiente local)
- Sem rate limiting (melhoria futura)

---

## CI/CD

O arquivo `.github/workflows/ci-cd.yml` executa automaticamente a cada push:

1. Build das imagens Docker
2. Execução dos testes com pytest
