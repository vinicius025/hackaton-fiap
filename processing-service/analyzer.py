import base64
import json
import logging
import os
import re
import fitz  # PyMuPDF — converte PDF em imagem
from PIL import Image
from openai import OpenAI
import io

logger = logging.getLogger(__name__)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Instrução que a IA deve seguir — obriga resposta em JSON estruturado
SYSTEM_PROMPT = """Você é um especialista em arquitetura de software.
Analise o diagrama enviado e responda SOMENTE com um JSON válido, sem texto extra.
Regras:
- Não invente componentes que não estão no diagrama.
- Severidade dos riscos: use apenas ALTO, MEDIO ou BAIXO.
- Prioridade das recomendações: use apenas ALTA, MEDIA ou BAIXA.
"""

USER_PROMPT = """Analise este diagrama e retorne SOMENTE o JSON abaixo preenchido:
{
  "resumo": "Descreva a arquitetura em 2 frases",
  "componentes": [
    {"nome": "...", "tipo": "...", "descricao": "..."}
  ],
  "riscos": [
    {"severidade": "ALTO|MEDIO|BAIXO", "titulo": "...", "descricao": "..."}
  ],
  "recomendacoes": [
    {"prioridade": "ALTA|MEDIA|BAIXA", "titulo": "...", "descricao": "..."}
  ]
}"""


def image_to_base64(file_path: str, content_type: str) -> str:
    """Converte imagem ou PDF para base64 para enviar à IA."""
    if content_type == "application/pdf":
        # Abre o PDF e converte a primeira página em imagem
        doc = fitz.open(file_path)
        page = doc[0]
        pix = page.get_pixmap(dpi=150)
        img_bytes = pix.tobytes("png")
        doc.close()
    else:
        # Abre a imagem e normaliza para PNG
        with open(file_path, "rb") as f:
            raw = f.read()
        img = Image.open(io.BytesIO(raw)).convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        img_bytes = buf.getvalue()

    return base64.standard_b64encode(img_bytes).decode("utf-8")


def analyze_diagram(file_path: str, content_type: str) -> dict:
    """Envia o diagrama para o GPT-4o e retorna o relatório estruturado."""
    logger.info(f"Analisando diagrama: {file_path}")

    image_b64 = image_to_base64(file_path, content_type)

    # Chama o GPT-4o Vision com a imagem e o prompt
    response = client.chat.completions.create(
        model="gpt-4o",
        max_tokens=2048,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{image_b64}",
                            "detail": "high",
                        },
                    },
                    {"type": "text", "text": USER_PROMPT},
                ],
            },
        ],
    )

    raw = response.choices[0].message.content
    logger.info(f"Resposta recebida. Tokens usados: {response.usage.completion_tokens}")

    # Extrai o JSON da resposta (guardrail: ignora texto extra)
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        raise ValueError("A IA não retornou um JSON válido.")

    result = json.loads(match.group())
    logger.info(f"Análise concluída: {len(result.get('componentes', []))} componentes encontrados.")
    return result
