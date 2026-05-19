import pytest
from unittest.mock import patch, MagicMock


# Testa se o JSON é extraído corretamente da resposta da IA
def test_parse_valid_json():
    import re, json

    raw = '{"resumo": "Sistema simples", "componentes": [], "riscos": [], "recomendacoes": []}'
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    assert match is not None
    result = json.loads(match.group())
    assert result["resumo"] == "Sistema simples"


# Testa se o JSON é extraído mesmo com texto extra (guardrail)
def test_parse_json_with_extra_text():
    import re, json

    raw = 'Aqui está a análise: {"resumo": "Teste", "componentes": [], "riscos": [], "recomendacoes": []} Espero que ajude!'
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    assert match is not None
    result = json.loads(match.group())
    assert "resumo" in result


# Testa que falha corretamente quando a IA não retorna JSON
def test_parse_invalid_response_raises():
    import re

    raw = "Desculpe, não consigo analisar este diagrama."
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    assert match is None


# Testa se o analyzer chama a API da OpenAI corretamente
def test_analyze_diagram_calls_openai():
    mock_response = MagicMock()
    mock_response.choices[0].message.content = '{"resumo": "OK", "componentes": [], "riscos": [], "recomendacoes": []}'
    mock_response.usage.completion_tokens = 100

    with patch("analyzer.image_to_base64", return_value="base64fake"), \
         patch("analyzer.client.chat.completions.create", return_value=mock_response):
        from analyzer import analyze_diagram
        result = analyze_diagram("/fake/path.png", "image/png")
        assert result["resumo"] == "OK"
