# Pull, Otimização e Avaliação de Prompts com LangChain e LangSmith

Projeto do desafio MBA IA: pull de um prompt de baixa qualidade do LangSmith Prompt Hub, otimização com técnicas avançadas de Prompt Engineering, push da versão otimizada de volta ao Hub e avaliação automática por 5 métricas (Helpfulness, Correctness, F1-Score, Clarity, Precision).

---

## Técnicas Aplicadas (Fase 2)

O prompt `prompts/bug_to_user_story_v1.yml` tinha problemas clássicos de baixa qualidade: a variável `{bug_report}` duplicada no system e no user prompt, nenhuma persona definida, instruções vagas ("crie uma user story a partir dele"), zero exemplos e nenhuma regra sobre formato ou edge cases.

A refatoração em `prompts/bug_to_user_story_v2.yml` aplica três técnicas:

### 1. Role Prompting
O prompt define explicitamente a persona: *"Você é um Product Manager Sênior com mais de 10 anos de experiência em metodologias ágeis (Scrum/Kanban)..."*.

**Por quê:** dar ao modelo um papel especializado ancora o vocabulário, o nível de detalhe e os critérios de qualidade esperados de um PM sênior — em vez de uma resposta genérica de "assistente".

### 2. Few-shot Learning (obrigatório)
O `system_prompt` inclui 3 exemplos completos de entrada/saída, cobrindo os três níveis de complexidade do dataset:
- **Simples** — bug de UI sem contexto técnico (botão de redefinição de senha).
- **Médio** — bug com contexto técnico (log de erro `FCM token invalid`), mostrando a seção "Contexto Técnico".
- **Complexo** — bug crítico com múltiplos problemas e impacto financeiro, mostrando todas as seções extras (Critérios Técnicos, Tasks Técnicas Sugeridas, Contexto do Bug com severidade).

**Por quê:** os exemplos ensinam o modelo, por demonstração, exatamente qual estrutura usar em cada nível de complexidade — muito mais eficaz do que apenas descrever a regra em texto.

### 3. Chain of Thought (oculto)
O prompt instrui um raciocínio interno em 5 passos (identificar persona → ação → benefício → classificar complexidade → escolher seções), mas deixa explícito: *"Apresente APENAS o resultado final formatado — nunca exponha o raciocínio interno"*.

**Por quê:** CoT melhora a qualidade do raciocínio (classificação correta da complexidade do bug, escolha das seções certas), mas expor o raciocínio na resposta final prejudicaria a métrica de Clarity (a resposta ficaria poluída com passos de análise em vez do artefato final limpo). Por isso o raciocínio é guiado, mas escondido.

Além disso, o prompt v2 inclui regras explícitas (formato Given-When-Then obrigatório, proibição de alucinar dados ausentes, uso de placeholders `[entre colchetes]` quando falta informação) e tratamento de edge cases (bug ambíguo → inferir persona pelo domínio; bug sem contexto técnico → omitir seção técnica; bug crítico → seções adicionais de severidade e tasks técnicas).

---

## Resultados Finais

- **Dataset de avaliação (15 exemplos, público):** https://smith.langchain.com/public/f6935882-e416-469b-be0a-ba5a05f89ad6/d
- **Projeto no LangSmith (traces das execuções):** `prompt-optimization-challenge` — https://smith.langchain.com/projects (requer login; ver traces públicos abaixo para acesso sem login)
- **Tracing detalhado de exemplos individuais (links públicos, sem login):**
  1. https://smith.langchain.com/public/02527336-2f01-4043-aa34-86273d4bb9cd/r
  2. https://smith.langchain.com/public/9be55a3f-75d1-4dc2-93f0-4c1f8d8d3994/r
  3. https://smith.langchain.com/public/94b74428-7568-4f22-8fa1-15d4cee7e5b0/r
  4. https://smith.langchain.com/public/da6b6ce4-460b-4590-8dab-7b5c35579a44/r
  5. https://smith.langchain.com/public/a4482f96-f130-466c-a927-e0fdf4cf33f6/r

### Tabela comparativa v1 vs v2

| Métrica | v1 (baixa qualidade) | v2 (otimizado) | Meta |
|---|---|---|---|
| Helpfulness | ~0.45 ✗ (exemplo ilustrativo do enunciado) | **0.81 ✓** | ≥ 0.8 |
| Correctness | ~0.52 ✗ | **0.81 ✓** | ≥ 0.8 |
| F1-Score | ~0.48 ✗ | **0.81 ✓** | ≥ 0.8 |
| Clarity | ~0.50 ✗ | **0.80 ✓** | ≥ 0.8 |
| Precision | ~0.46 ✗ | **0.81 ✓** | ≥ 0.8 |

**Média geral v2: 0.8097 — APROVADO** (rodada com `LLM_PROVIDER=openai`, `LLM_MODEL=gpt-4o-mini`, `EVAL_MODEL=gpt-4o-mini`, saída real de `python src/evaluate.py` contra os 15 exemplos do dataset).

Os valores de v1 acima são os do exemplo ilustrativo do enunciado do desafio (o v1 real não precisa ser reavaliado — ele existe só como ponto de partida).

> **Nota sobre o provider usado na avaliação final:** a implementação suporta tanto Google Gemini quanto OpenAI (ver `src/utils.py::get_llm`). Na prática, o free tier do Gemini (`gemini-3.5-flash`) tem cota real de ~20 requisições/dia por projeto — insuficiente para uma avaliação completa (15 exemplos × 4 chamadas de LLM = 60 requisições), mesmo com o retry/backoff implementado em `invoke_with_retry` (`src/utils.py`). A avaliação final acima foi rodada com OpenAI (`gpt-4o-mini`) para evitar esse limite. Ambos os providers funcionam; veja a seção "Como Executar" para configurar qualquer um dos dois.

---

## Como Executar

### Pré-requisitos

- Python 3.9+
- Conta no [LangSmith](https://smith.langchain.com/) (crie gratuitamente e gere uma API Key em Settings → API Keys)
- Uma API Key de LLM:
  - **OpenAI (recomendado para rodar a avaliação completa sem travar em rate limit):** https://platform.openai.com/api-keys — usar `gpt-4o-mini` (barato e suficiente)
  - **Google Gemini (gratuito, mas cota real limitada):** https://aistudio.google.com/app/apikey — ver nota abaixo antes de escolher esta opção

### 1. Instalar dependências

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configurar variáveis de ambiente

Copie `.env.example` para `.env` e preencha:

```bash
cp .env.example .env
```

```env
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=seu_valor_aqui
LANGSMITH_PROJECT=prompt-optimization-challenge

USERNAME_LANGSMITH_HUB=seu_username_do_langsmith

OPENAI_API_KEY=seu_valor_aqui
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
EVAL_MODEL=gpt-4o-mini
```

> Para descobrir seu `USERNAME_LANGSMITH_HUB`: publique qualquer prompt no Hub, abra-o e clique no ícone de cadeado (🔒) — o username aparece na URL/handle.

> **Nota sobre o provider/modelo (testado na prática):** `gemini-2.5-flash` (citado no enunciado) está descontinuado para chaves novas (`404 ... no longer available to new users`). `gemini-3.5-flash` funciona, mas na prática o free tier tem cota real de **~20 requisições/dia por projeto** (não ~1500/dia como poderia se esperar) — uma avaliação completa (15 exemplos × 4 chamadas de LLM = 60 requisições) estoura essa cota no meio da execução, mesmo com o retry/backoff implementado em `invoke_with_retry` (`src/utils.py`), porque o limite é diário, não só de rajada. Variantes "lite" (`gemini-2.0-flash-lite`, `gemini-2.5-flash-lite`) retornaram `limit: 0` ou `404` para chaves novas. Criar uma nova API key não necessariamente resolve, caso ela caia no mesmo projeto Google Cloud (a cota é por projeto, não por chave — confirme que está criando a key em um projeto novo). Por isso o `LLM_PROVIDER=openai` com `gpt-4o-mini` é a opção recomendada para rodar `src/evaluate.py` de ponta a ponta sem interrupção. Se preferir Gemini mesmo assim, rode `python -c "import google.generativeai as genai; genai.configure(api_key='SUA_KEY'); [print(m.name) for m in genai.list_models()]"` para ver os modelos disponíveis na sua chave.

### 3. Pull do prompt de baixa qualidade

```bash
python src/pull_prompts.py
```

Isso salva `prompts/bug_to_user_story_v1.yml` localmente (o arquivo já vem incluso no repositório, então este passo serve para confirmar que sua conexão com o LangSmith está funcionando).

### 4. Prompt otimizado (v2)

`prompts/bug_to_user_story_v2.yml` já está pronto com as técnicas descritas acima. Ajuste-o à vontade caso queira iterar em cima do que foi entregue.

### 5. Push do prompt otimizado

```bash
python src/push_prompts.py
```

Publica `{USERNAME_LANGSMITH_HUB}/bug_to_user_story_v2` como prompt público no Hub, com tags e técnicas aplicadas nos metadados.

### 6. Avaliação

```bash
python src/evaluate.py
```

Cria (ou reutiliza) o dataset de avaliação no LangSmith a partir de `datasets/bug_to_user_story.jsonl` (15 exemplos), executa o prompt v2 contra os 15 exemplos e imprime as 5 métricas no terminal com status ✓/✗.

### 7. Testes de validação estrutural (não fazem chamadas de LLM)

```bash
pytest tests/test_prompts.py -v
```

### 8. Iterar

Se alguma métrica ficar abaixo de 0.8: edite `prompts/bug_to_user_story_v2.yml`, rode `python src/push_prompts.py` novamente e reavalie com `python src/evaluate.py`. Espere de 3 a 5 iterações.

---

## Estrutura do projeto

```
.
├── .env.example
├── requirements.txt
├── README.md
├── prompts/
│   ├── bug_to_user_story_v1.yml   # prompt original de baixa qualidade
│   └── bug_to_user_story_v2.yml   # prompt otimizado
├── datasets/
│   └── bug_to_user_story.jsonl    # 15 exemplos (5 simples, 7 médios, 3 complexos)
├── src/
│   ├── pull_prompts.py
│   ├── push_prompts.py
│   ├── evaluate.py
│   ├── metrics.py
│   └── utils.py
└── tests/
    └── test_prompts.py
```
