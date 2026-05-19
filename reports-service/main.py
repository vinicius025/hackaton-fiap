import asyncio
import json
import logging
import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from models import Report, Session, create_tables
from consumer import start_consumer

logging.basicConfig(
    level=logging.INFO,
    format='{"time": "%(asctime)s", "level": "%(levelname)s", "service": "reports-service", "msg": "%(message)s"}',
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    # Inicia o consumidor da fila em segundo plano
    asyncio.create_task(start_consumer())
    yield


app = FastAPI(title="Reports Service", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/reports", status_code=201)
def create_report(body: dict):
    """Recebe o relatório do processing-service e salva no banco."""
    with Session() as session:
        report = Report(
            id=str(uuid.uuid4()),
            analysis_id=body["analysis_id"],
            resumo=body.get("resumo", ""),
            componentes=json.dumps(body.get("componentes", [])),
            riscos=json.dumps(body.get("riscos", [])),
            recomendacoes=json.dumps(body.get("recomendacoes", [])),
        )
        session.merge(report)
        session.commit()
    return {"ok": True}


@app.get("/reports/{analysis_id}")
def get_report(analysis_id: str):
    """Retorna o relatório de uma análise."""
    with Session() as session:
        report = session.query(Report).filter(Report.analysis_id == analysis_id).first()

    if not report:
        raise HTTPException(status_code=404, detail="Relatório ainda não disponível.")

    return {
        "report_id":      report.id,
        "analysis_id":    report.analysis_id,
        "resumo":         report.resumo,
        "componentes":    json.loads(report.componentes),
        "riscos":         json.loads(report.riscos),
        "recomendacoes":  json.loads(report.recomendacoes),
        "gerado_em":      report.created_at,
    }
