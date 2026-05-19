import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, HTTPException
from models import create_tables
from service import save_file, create_analysis, get_analysis, update_status
from publisher import publish_diagram

logging.basicConfig(
    level=logging.INFO,
    format='{"time": "%(asctime)s", "level": "%(levelname)s", "service": "upload-service", "msg": "%(message)s"}',
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(title="Upload Service", lifespan=lifespan)

ALLOWED_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/webp", "application/pdf"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/uploads", status_code=202)
async def upload_diagram(file: UploadFile = File(...)):
    # Valida o tipo do arquivo
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail=f"Tipo não suportado: {file.content_type}")

    # Valida o tamanho (máx 20MB)
    content = await file.read()
    if len(content) > 20 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Arquivo muito grande. Máximo 20MB.")

    # Salva o arquivo e cria o registro no banco
    file_path = save_file(file.filename, content)
    analysis = create_analysis(file.filename, file_path)

    # Publica na fila para o serviço de processamento
    await publish_diagram(analysis.id, file_path, file.content_type)

    return {
        "analysis_id": analysis.id,
        "filename": analysis.filename,
        "status": analysis.status,
        "mensagem": "Diagrama recebido e enfileirado para análise.",
    }


@app.get("/uploads/{analysis_id}/status")
def get_status(analysis_id: str):
    analysis = get_analysis(analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Análise não encontrada.")
    return {
        "analysis_id": analysis.id,
        "filename": analysis.filename,
        "status": analysis.status,
        "error_msg": analysis.error_msg,
        "created_at": analysis.created_at,
        "updated_at": analysis.updated_at,
    }


@app.put("/uploads/{analysis_id}/status")
def put_status(analysis_id: str, body: dict):
    update_status(analysis_id, body["status"], body.get("error_msg"))
    return {"ok": True}
