import os
import uuid
import logging
from datetime import datetime
from models import Analysis, Session

logger = logging.getLogger(__name__)
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "/uploads")


def save_file(filename: str, content: bytes) -> str:
    """Salva o arquivo no disco e retorna o caminho."""
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    ext = filename.rsplit(".", 1)[-1] if "." in filename else "bin"
    path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}.{ext}")
    with open(path, "wb") as f:
        f.write(content)
    return path


def create_analysis(filename: str, file_path: str) -> Analysis:
    """Cria um registro de análise no banco com status RECEIVED."""
    with Session() as session:
        analysis = Analysis(
            id=str(uuid.uuid4()),
            filename=filename,
            file_path=file_path,
            status="RECEIVED",
        )
        session.add(analysis)
        session.commit()
        session.refresh(analysis)
        logger.info(f"Análise criada: {analysis.id}")
        return analysis


def get_analysis(analysis_id: str) -> Analysis | None:
    """Busca uma análise pelo ID."""
    with Session() as session:
        return session.query(Analysis).filter(Analysis.id == analysis_id).first()


def update_status(analysis_id: str, status: str, error_msg: str = None):
    """Atualiza o status de uma análise."""
    with Session() as session:
        session.query(Analysis).filter(Analysis.id == analysis_id).update({
            "status": status,
            "error_msg": error_msg,
            "updated_at": datetime.utcnow(),
        })
        session.commit()
        logger.info(f"Status atualizado: {analysis_id} → {status}")
