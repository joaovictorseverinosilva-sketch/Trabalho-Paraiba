const ragForm = document.getElementById('rag-form');
const ragResult = document.getElementById('rag-result');

ragForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const dados = new FormData(ragForm);
    const chave = localStorage.getItem('GEMINI_API_KEY');
    const botao = ragForm.querySelector('button[type="submit"]');

    botao.disabled = true;
    ragResult.textContent = 'Consultando o banco de dados…';
    try {
        const resposta = await fetch(ragForm.action, {
            method: 'POST',
            body: dados,
            headers: chave ? { 'X-Gemini-Key': chave } : {},
        });
        if (resposta.redirected) {
            window.location.assign(resposta.url);
            return;
        }
        const pagina = new DOMParser().parseFromString(await resposta.text(), 'text/html');
        const resultado = pagina.getElementById('rag-result');
        if (!resultado) {
            throw new Error('Resposta inesperada.');
        }
        ragResult.replaceChildren(...resultado.childNodes);
    } catch {
        ragResult.textContent = 'Não foi possível concluir a consulta. Recarregue a página e tente novamente.';
    } finally {
        botao.disabled = false;
    }
});
