import json
import pytest
from unittest.mock import patch, MagicMock


# Testa se o relatório é salvo corretamente no banco
def test_save_report_persists_data():
    mock_session = MagicMock()
    mock_session.__enter__ = MagicMock(return_value=mock_session)
    mock_session.__exit__ = MagicMock(return_value=False)

    with patch("consumer.Session", return_value=mock_session):
        from consumer import save_report
        save_report({
            "analysis_id": "abc-123",
            "resumo": "Sistema de e-commerce",
            "componentes": [{"nome": "API Gateway", "tipo": "Gateway", "descricao": "Entrada"}],
            "riscos": [],
            "recomendacoes": [],
        })
        mock_session.merge.assert_called_once()
        mock_session.commit.assert_called_once()


# Testa se os dados do relatório são serializados corretamente em JSON
def test_json_serialization():
    componentes = [{"nome": "API Gateway", "tipo": "Gateway", "descricao": "Entrada"}]
    serialized  = json.dumps(componentes)
    restored    = json.loads(serialized)
    assert restored[0]["nome"] == "API Gateway"


# Testa se retorna 404 quando relatório não existe
def test_get_report_not_found():
    from fastapi.testclient import TestClient

    with patch("main.Session") as mock_session_cls:
        mock_session = MagicMock()
        mock_session.__enter__ = MagicMock(return_value=mock_session)
        mock_session.__exit__  = MagicMock(return_value=False)
        mock_session.query.return_value.filter.return_value.first.return_value = None
        mock_session_cls.return_value = mock_session

        from main import app
        client   = TestClient(app)
        response = client.get("/reports/id-inexistente")
        assert response.status_code == 404
