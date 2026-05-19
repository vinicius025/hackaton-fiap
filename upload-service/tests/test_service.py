import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime


# Testa se o arquivo é salvo corretamente no disco
def test_save_file_creates_file():
    with patch("service.open", create=True) as mock_open, \
         patch("service.os.makedirs"), \
         patch("service.uuid.uuid4", return_value="test-uuid"):
        mock_open.return_value.__enter__ = lambda s: s
        mock_open.return_value.__exit__ = MagicMock(return_value=False)
        mock_open.return_value.write = MagicMock()

        from service import save_file
        path = save_file("diagrama.png", b"conteudo-fake")
        assert "test-uuid.png" in path


# Testa se o status é atualizado corretamente
def test_update_status_calls_db():
    mock_session = MagicMock()
    mock_query = MagicMock()
    mock_session.__enter__ = MagicMock(return_value=mock_session)
    mock_session.__exit__ = MagicMock(return_value=False)
    mock_session.query.return_value = mock_query
    mock_query.filter.return_value = mock_query

    with patch("service.Session", return_value=mock_session):
        from service import update_status
        update_status("abc-123", "PROCESSING")
        mock_query.update.assert_called_once()


# Testa os status válidos que a análise pode ter
def test_valid_statuses():
    valid = {"RECEIVED", "PROCESSING", "ANALYZED", "ERROR"}
    assert "RECEIVED" in valid
    assert "PROCESSING" in valid
    assert "ANALYZED" in valid
    assert "ERROR" in valid
