import logging
import os

import httpx

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from google import genai
from google.genai.errors import APIError

from .rag import busca_semantica, busca_simples, fontes_do_banco, gerar_resposta

logger = logging.getLogger(__name__)


@login_required(login_url='login')
@require_http_methods(['GET', 'POST'])
def consulta_rag(request):
    contexto = {'active_page': 'rag', 'modo': 'simples'}
    status = 200
    if request.method == 'POST':
        pergunta = request.POST.get('pergunta', '').strip()
        modo = request.POST.get('modo', '')
        contexto.update(pergunta=pergunta, modo=modo)
        chave = (
            os.getenv('GEMINI_API_KEY', '').strip()
            or request.headers.get('X-Gemini-Key', '').strip()
        )
        if not pergunta or len(pergunta) > 1000 or modo not in ('simples', 'semantica'):
            contexto['erro'] = 'Digite uma pergunta de até 1.000 caracteres e selecione um modo válido.'
            status = 400
        elif not chave:
            contexto['erro'] = 'Configure a chave Gemini no menu do NotaVision ou no servidor.'
            status = 503
        else:
            try:
                fontes = list(fontes_do_banco())
                with genai.Client(api_key=chave, http_options={'timeout': 30000}) as client:
                    if modo == 'simples':
                        recuperadas = busca_simples(pergunta, fontes)
                    else:
                        recuperadas = busca_semantica(client, pergunta, fontes) if fontes else []
                    if recuperadas:
                        contexto['resposta'] = gerar_resposta(client, pergunta, recuperadas)
                        contexto['fontes'] = recuperadas
                    else:
                        contexto['aviso'] = 'Nenhum registro relevante encontrado para esta pergunta.'
            except (APIError, httpx.RequestError, ValueError) as erro:
                logger.warning('Falha na consulta Gemini (%s).', type(erro).__name__)
                contexto['erro'] = 'O Gemini não retornou o resultado. Confira a chave e a cota e tente novamente.'
                status = 502
    return render(request, 'extrator/rag.html', contexto, status=status)
