# NotaVision — Sistema Administrativo-Financeiro

Projeto acadêmico da Universidade de Rio Verde (UniRV). A N2 cobre a extração
e o lançamento de notas fiscais. A **Etapa 3 (N3)** acrescenta consultas em
linguagem natural sobre os dados cadastrados.

**[Abrir o NotaVision em produção](https://notavision-paraiba-n3.onrender.com/)**

## Etapa 3 (N3) — Consulta RAG

A tela [Consulta RAG](https://notavision-paraiba-n3.onrender.com/consulta-rag/)
consulta pessoas, classificações, movimentos de contas e parcelas no banco
de dados. O sistema recupera até seis registros, envia o contexto ao Gemini
e exibe a resposta em português junto com os registros recuperados.

| Modo | Como recupera os registros | Peso na Etapa 3 |
| --- | --- | --- |
| **Simples** | Busca por palavras-chave, sem diferenciar maiúsculas e acentos. | 25% |
| **Semântica** | Gera embeddings para a pergunta e os registros e ordena os resultados por similaridade de cosseno. | 35% |

Os embeddings dos registros são reutilizados por até uma hora. Alterações nos
dados geram uma nova chave de cache. O CPF/CNPJ cadastrado não é incluído no
contexto da consulta.

### Como testar e reproduzir a entrega

1. Entre no [NotaVision](https://notavision-paraiba-n3.onrender.com/).
2. Abra a engrenagem, cole sua chave do Google AI Studio e clique em
   **Testar e salvar**. Aguarde a confirmação da conexão.
3. Abra **Atividade Acadêmica (N3) → Consulta RAG**.
4. Pergunte **“Quais classificações de despesas com manutenção estão cadastradas?”**.
5. Selecione **Simples**, clique em **Consultar** e capture a tela com o resultado.
6. Repita com **Semântica**. A entrega pede uma captura do retorno de cada modo.

As duas consultas foram executadas em produção com respostas reais do Gemini.
Ambas identificaram **Manutenção e Operação** entre os registros cadastrados.
Se estiver usando outro banco de dados, faça uma pergunta sobre um registro
já cadastrado nessa base.

## Etapas anteriores (N2)

### 🔹 1ª Etapa: Extração de notas fiscais com Gemini
- **Upload de Notas Fiscais (PDF):** Suporte a DANFE, NF-e de insumos, maquinários e serviços com Drag & Drop intuitivo.
- **Botão de Teste do Professor:** Carregamento imediato com 1 clique da DANFE de teste (`DANFE_000084682_IGUACU_teste_professor.pdf` - Iguaçu Máquinas Agrícolas Ltda).
- **Dados extraídos pelo Gemini:**
  - Extração de Emitente/Fornecedor (Razão Social, Nome Fantasia, CNPJ).
  - Extração de Destinatário/Faturado (Nome Completo, CPF/CNPJ).
  - Dados da Nota: Número, Data de Emissão, Data de Vencimento, Valor Total, Parcelas.
  - Classificação inteligente de despesas nas **9 Categorias Oficiais**.
- **Modo demonstrativo:** Sem chave configurada, a tela apresenta dados de exemplo identificados como demonstração.
- **Exportação:** Cópia para área de transferência e download estruturado em formato `.JSON`.

---

### 🔹 2ª Etapa: Análise de Dados e Lançamento Automático
Conforme especificado nas instruções da 2ª Etapa:
- **Consulta no Banco de Dados em Tempo Real:**
  - **FORNECEDOR:** Consulta por CNPJ / Razão Social com badges dinâmicos (`EXISTE – ID: XX` ou `NÃO EXISTE · Criará novo`).
  - **FATURADO:** Consulta por CPF / Nome com badges dinâmicos (`EXISTE – ID: XX` ou `NÃO EXISTE · Criará novo`).
  - **DESPESA:** Consulta a classificação da despesa no banco (`EXISTE – ID: XX` ou `NÃO EXISTE · Criará nova`).
- **Lançamento Automático em 1 Clique (`LANÇAR NO BANCO`):**
  1. Cria o novo Fornecedor caso não exista.
  2. Cria o novo Faturado caso não exista.
  3. Cria a nova Despesa caso não exista.
  4. Registra o **Movimento de Contas** (`Tipo: APAGAR`, valor, emissão, produtos).
  5. Cria a **Parcela de Contas** com identificação única (`NF-...-P1`) e vencimento.
  6. Emite notificação de sucesso e atualiza a tela com os IDs vinculados.

---

### 🔹 Módulos de Manutenção (CRUDs) & Regras de Negócio
Layout e UX espelhados nos componentes de CRUD do Farm-Fin:
- **MANTER PESSOAS (`/pessoas/`):** Gestão de Fornecedores, Clientes e Faturados.
- **MANTER CLASSIFICAÇÃO (`/classificacoes/`):** Gestão de Tipos de Despesas e Receitas.
- **REGISTRAR CONTAS (`/contas/`):** Contas a Pagar e a Receber com suporte a **uma ou mais Classificações** (ManyToMany) e **uma ou mais Parcelas** com vencimentos distintos.

#### Regras de Negócio e Layout:
1. **Exclusão Lógica:** Cadastros nunca são apagados fisicamente (`STATUS = INATIVO`).
2. **Reativação:** Possibilidade de reativar registros inativos (`STATUS = ATIVO`).
3. **Carregamento automático:** Pessoas, Classificações e Contas mostram os registros ativos ao abrir. Use a busca e os filtros para refinar a lista.
4. **TODOS Carrega Ativos:** O botão "TODOS" lista apenas os registros com `STATUS = ATIVO`.
5. **Indexação por Coluna:** Cabeçalhos da tabela são clicáveis para ordenação ascendente/descendente com indicadores visuais.
6. **Busca por Múltiplos Elementos:** Pesquisa simultânea por nome, documento, tipo ou status.
7. **Campos de Status Ocultos:** No cadastro (`CREATE`) o campo status é oculto com valor padrão `ATIVO`, e no `UPDATE` permanece oculto.

---

## 🎨 Design System & Estética (Espelhado Farm-Fin)
- **Clay Design System:** Efeitos de profundidade suave, bordas arredondadas e cartões com sombras delicadas.
- **AppShell Responsivo:** Barra lateral com seções colapsáveis, badges de contagem e gaveta retrátil para dispositivos móveis.
- **Paleta de Cores NotaVision:**
  - Primária: `#6366f1` / `#4f46e5` (Índigo e Violeta Elétrico)
  - Secundária: `#1e293b` / `#0f172a` (Slate Escuro e Grafite)
  - Acentos: `#10b981` (Esmeralda), `#14b8a6` (Teal), `#f59e0b` (Âmbar) e `#ef4444` (Coral)
- **Modo Noturno / Claro:** Alternância suave com persistência local (`localStorage`).

---

## Como executar localmente

Use Python 3.11 ou superior. Na raiz do repositório, instale as dependências,
aplique as migrações, crie um usuário administrativo local e inicie o Django:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Abra [o NotaVision local](http://127.0.0.1:8000/) e entre com o usuário criado.
Configure sua chave Gemini pela engrenagem para testar a extração e a consulta RAG.

### Configuração no servidor

| Variável | Finalidade |
| --- | --- |
| `NOTAVISION_ADMIN_PASSWORD` | Senha do usuário administrativo `admin123` provisionado pela migração. Configure no ambiente do Render antes de iniciar o serviço. |
| `GEMINI_API_KEY` | Chave opcional do servidor, usada quando o navegador não envia uma chave. |
| `GEMINI_EXTRACT_MODEL` e `GEMINI_RAG_MODEL` | Modelos de geração. Ambos usam `gemini-3.5-flash-lite` por padrão. |
| `GEMINI_EMBEDDING_MODEL` | Modelo de embeddings. O padrão é `gemini-embedding-001`. |

No Render, o serviço aplica as migrações antes de iniciar o Gunicorn. O plano
gratuito não tem disco persistente, então alterações no SQLite podem ser perdidas
em reinicializações ou novos deploys.

## 📂 Estrutura do Banco de Dados
- **`Pessoa`**: Razão Social, Nome Fantasia, CPF/CNPJ, Tipo (`FORNECEDOR`, `CLIENTE`, `FATURADO`, `CLIENTE-FORNECEDOR`), Status (`ATIVO`, `INATIVO`).
- **`Classificacao`**: Tipo (`DESPESA`, `RECEITA`), Descrição, Status (`ATIVO`, `INATIVO`).
- **`MovimentoContas`**: Tipo (`APAGAR`, `RECEBER`), Nº Documento, Descrição, Data de Emissão, Valor Total, Pessoa (FK), Faturado (FK), Classificações (ManyToMany), Status.
- **`ParcelaContas`**: Movimento (FK), Identificação Única, Número da Parcela, Valor, Data de Vencimento, Status.
