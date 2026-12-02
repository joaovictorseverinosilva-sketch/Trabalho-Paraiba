from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from .gemini import GEMINI_ERRORS, chave_gemini, cliente_gemini, erro_gemini
from .rag import busca_semantica, busca_simples, fontes_do_banco, gerar_resposta


@login_required(login_url='login')
@require_http_methods(['GET', 'POST'])
def consulta_rag(request):
    contexto = {'active_page': 'rag', 'modo': 'simples'}
    status = 200
    if request.method == 'POST':
        pergunta = request.POST.get('pergunta', '').strip()
        modo = request.POST.get('modo', '')
        contexto.update(pergunta=pergunta, modo=modo)
        chave = chave_gemini(request)
        if not pergunta or len(pergunta) > 1000 or modo not in ('simples', 'semantica'):
            contexto['erro'] = 'Digite uma pergunta de até 1.000 caracteres e selecione um modo válido.'
            status = 400
        elif not chave:
            contexto['erro'] = 'Configure a chave Gemini no menu do NotaVision ou no servidor.'
            status = 503
        else:
            try:
                fontes = list(fontes_do_banco())
                with cliente_gemini(chave) as client:
                    if modo == 'simples':
                        recuperadas = busca_simples(pergunta, fontes)
                    else:
                        recuperadas = busca_semantica(client, pergunta, fontes) if fontes else []
                    if recuperadas:
                        contexto['resposta'] = gerar_resposta(client, pergunta, recuperadas)
                        contexto['fontes'] = recuperadas
                    else:
                        contexto['aviso'] = 'Nenhum registro relevante encontrado para esta pergunta.'
            except GEMINI_ERRORS as erro:
                status, contexto['erro'] = erro_gemini(erro)
    return render(request, 'extrator/rag.html', contexto, status=status)
