import os

import httpx
from google import genai
from google.genai.errors import APIError

DEFAULT_MODEL = 'gemini-3.5-flash-lite'
GEMINI_ERRORS = (APIError, httpx.RequestError, ValueError)


def chave_gemini(request):
    return (
        request.headers.get('X-Gemini-Key', '').strip()
        or request.POST.get('api_key', '').strip()
        or os.getenv('GEMINI_API_KEY', '').strip()
    )


def cliente_gemini(chave):
    return genai.Client(api_key=chave, vertexai=False, http_options={'timeout': 20000})


def modelo_gemini(variavel):
    return os.getenv(variavel, '').strip() or DEFAULT_MODEL


def erro_gemini(erro):
    """Traduz falhas do provedor sem expor seu corpo ou a chave."""
    codigo = getattr(erro, 'code', None)
    detalhes = getattr(erro, 'details', None)
    if isinstance(detalhes, dict):
        corpo = detalhes.get('error', detalhes)
        detalhes = corpo.get('details', []) if isinstance(corpo, dict) else []
    motivos = {
        item.get('reason') for item in detalhes or [] if isinstance(item, dict)
    }
    if codigo == 401 or 'API_KEY_INVALID' in motivos:
        return 400, 'O Google rejeitou a chave. Copie uma chave ativa do Google AI Studio.'
    if codigo == 403:
        return 403, 'O Google bloqueou o acesso. Confira as permissões e restrições da chave.'
    if codigo == 404:
        return 502, 'O modelo configurado não está disponível para esta chave.'
    if codigo == 429:
        return 429, 'A cota do Gemini foi atingida. Confira os limites do projeto no Google AI Studio.'
    if codigo == 400:
        return 400, 'O Gemini rejeitou a solicitação. Confira a chave e a configuração do projeto.'
    if isinstance(erro, httpx.RequestError) or codigo == 504:
        return 504, 'O servidor não conseguiu concluir a conexão com o Gemini. Tente novamente.'
    return 502, 'O Gemini não retornou um resultado válido. Tente novamente.'
