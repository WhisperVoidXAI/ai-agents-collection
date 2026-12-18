# AI Agents Collection

[![CI](https://github.com/WhisperVoidXAI/ai-agents-collection/actions/workflows/ci.yml/badge.svg)](https://github.com/WhisperVoidXAI/ai-agents-collection/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Agents](https://img.shields.io/badge/agents-50-purple)
![License](https://img.shields.io/badge/license-MIT-green)

**50 practical AI agents** for business operations, marketing, personal productivity, research and writing,
all running on one small framework (`agentkit`). Every LLM agent returns **validated, structured JSON**
plus a readable Markdown report, and every agent can be used from the command line, from Python, or
over a REST API. Works with OpenAI or any OpenAI-compatible model server, and runs **fully offline in
mock mode** for demos and tests.

<div dir="rtl">

**بالعربية:** مجموعة من 50 وكيل ذكاء اصطناعي جاهز للاستخدام في خمسة مجالات: العمليات التجارية، التسويق، الإنتاجية
الشخصية، البحث والتحليل، والكتابة. تعمل كلها على إطار عمل موحد يضمن أن مخرجات النموذج JSON صحيح ومطابق
للمخطط، مع جولة تصحيح تلقائية عند الخطأ، وتقرير Markdown مقروء. يمكن تشغيل أي وكيل من سطر الأوامر أو من
بايثون أو عبر واجهة برمجية REST، ويمكن تجربتها كلها دون مفتاح API باستخدام وضع المحاكاة `--mock`.

</div>

## Quick start

```bash
git clone https://github.com/WhisperVoidXAI/ai-agents-collection.git
cd ai-agents-collection
pip install -r requirements.txt
cp .env.example .env            # add your OPENAI_API_KEY

python -m agentkit list                                   # all 50 agents
python -m agentkit run invoice-processor                  # uses the bundled example input
python -m agentkit run invoice-processor -i my_invoice.txt
python -m agentkit run resume-optimizer -i resume=cv.txt -i job=posting.txt
python -m agentkit run grammar-corrector -t "their going to the office tomorow"
python -m agentkit run personal-knowledge-base -q "What is RAG?"
python -m agentkit run swot-analysis --mock               # offline: no key, no cost
```

Each run prints the report and saves `outputs/<agent>/result.json` and `outputs/<agent>/report.md`.

## How it works

```
agents/<category>/<agent>/
├── agent.toml          # name, description, temperature, inputs
├── prompt.md           # role and rules (LLM agents)
├── schema.json         # the exact JSON structure the agent must return
├── agent.py            # rule-based / RAG agents only
├── examples/           # ready-to-run sample inputs
└── docs/               # original design notes
```

For an LLM agent, `agentkit`:

1. builds the system prompt from `prompt.md` + the output schema, and labels multiple inputs (e.g. *Resume* / *Job*);
2. calls the model in **JSON mode**;
3. parses the reply (tolerating code fences or extra text) and **validates it against `schema.json`** —
   every key, list and type, with precise paths such as `$.items[2].owner: missing`;
4. if anything is wrong, sends **one repair request** listing the exact problems; remaining issues are reported as warnings;
5. saves the JSON and renders a Markdown report.

Adding an agent means adding a folder — no code. The six productivity agents that need logic
(prioritisation, calendar conflicts, reminders, time blocking, habit tracking, and a RAG knowledge base
with an embedding cache) are plain Python modules exposing `run(inputs, llm, **options)`.

### Use from Python

```python
from agentkit import find_agent, run_agent
from agentkit.llm import get_llm

result = run_agent(find_agent("lead-qualifier"), get_llm(), text="Head of Ops at a 200-person logistics firm ...")
print(result.data["qualification_status"], result.data["recommended_action"])
```

### REST API

```bash
pip install fastapi uvicorn
uvicorn agentkit.api:app --reload          # interactive docs at http://127.0.0.1:8000/docs
curl -X POST localhost:8000/agents/grammar-corrector/run -H "Content-Type: application/json" \
     -d '{"inputs": {"text": "their going to the office tomorow"}}'
```

### Any model provider

Set `OPENAI_BASE_URL` and `AGENT_MODEL` to use Azure OpenAI, Groq, OpenRouter, a local Ollama/vLLM server, etc.

## The agents

### Business Operations

| Agent | What it does | Type |
|---|---|---|
| [`contract-clause-explainer`](agents/business/contract-clause-explainer) | Explains contract clauses in plain language and flags risks. | LLM |
| [`crm-data-enricher`](agents/business/crm-data-enricher) | Normalises and enriches raw CRM contact records. | LLM |
| [`customer-support-responder`](agents/business/customer-support-responder) | Drafts an empathetic, policy-aware reply to a customer message. | LLM |
| [`expense-categorizer`](agents/business/expense-categorizer) | Classifies expenses into accounting categories and highlights unusual spend. | LLM |
| [`invoice-processor`](agents/business/invoice-processor) | Extracts vendor, line items, tax and totals from an invoice and flags inconsistencies. | LLM |
| [`kpi-dashboard-insights`](agents/business/kpi-dashboard-insights) | Interprets KPI figures: trends, risks, opportunities and focus areas (Arabic prompt). | LLM |
| [`lead-qualifier`](agents/business/lead-qualifier) | Scores a sales lead against qualification criteria and explains the score. | LLM |
| [`sales-follow-up`](agents/business/sales-follow-up) | Writes a personalised follow-up message after a sales interaction. | LLM |
| [`sop-generator`](agents/business/sop-generator) | Turns a process description into a structured standard operating procedure. | LLM |
| [`vendor-comparison`](agents/business/vendor-comparison) | Compares vendors on consistent criteria and surfaces trade-offs (Arabic prompt). | LLM |

### Marketing & Growth

| Agent | What it does | Type |
|---|---|---|
| [`ab-test-designer`](agents/marketing/ab-test-designer) | Suggests A/B test hypotheses, variants and success metrics. | LLM |
| [`ad-copy-generator`](agents/marketing/ad-copy-generator) | Generates ad headlines and copy variants for a product and audience. | LLM |
| [`brand-voice-checker`](agents/marketing/brand-voice-checker) | Reviews content against brand-voice guidelines and suggests revisions. | LLM |
| [`campaign-performance-analyst`](agents/marketing/campaign-performance-analyst) | Analyses campaign metrics against goals (Arabic prompt). | LLM |
| [`customer-persona-builder`](agents/marketing/customer-persona-builder) | Builds customer personas from product and audience information. | LLM |
| [`email-marketing-writer`](agents/marketing/email-marketing-writer) | Writes marketing email subject lines and body copy. | LLM |
| [`funnel-optimizer`](agents/marketing/funnel-optimizer) | Finds drop-off points in a conversion funnel and suggests fixes. | LLM |
| [`influencer-outreach`](agents/marketing/influencer-outreach) | Drafts personalised influencer outreach messages. | LLM |
| [`product-launch-checklist`](agents/marketing/product-launch-checklist) | Creates a phased launch checklist with owners and risks. | LLM |
| [`social-media-scheduler`](agents/marketing/social-media-scheduler) | Plans a posting schedule across social channels. | LLM |

### Personal Productivity

| Agent | What it does | Type |
|---|---|---|
| [`calendar-conflict-resolver`](agents/productivity/calendar-conflict-resolver) | Detects overlapping or back-to-back events and suggests which one to move. | rule-based |
| [`daily-reflection`](agents/productivity/daily-reflection) | Turns notes about the day into wins, gaps, lessons and next steps. | LLM |
| [`email-summarizer`](agents/productivity/email-summarizer) | Summarises an email into key points, action items, deadlines and urgency. | LLM |
| [`habit-tracker`](agents/productivity/habit-tracker) | Measures habit consistency and streaks and flags habits needing attention. | rule-based |
| [`meeting-agenda-generator`](agents/productivity/meeting-agenda-generator) | Builds a timed meeting agenda with owners and expected outcomes. | LLM |
| [`notes-to-actions`](agents/productivity/notes-to-actions) | Extracts action items with owners, deadlines and priority from notes. | LLM |
| [`personal-knowledge-base`](agents/productivity/personal-knowledge-base) | Answers questions from your notes with embedding search and grounded generation. | RAG |
| [`smart-reminders`](agents/productivity/smart-reminders) | Schedules reminders before each deadline based on priority. | rule-based |
| [`task-prioritizer`](agents/productivity/task-prioritizer) | Scores tasks by urgency, impact, effort and blockers; returns Top 3, Next 5 and Defer lists. | rule-based |
| [`time-blocker`](agents/productivity/time-blocker) | Fits prioritised tasks into a workday with buffers; reports what does not fit. | rule-based |

### Research & Analysis

| Agent | What it does | Type |
|---|---|---|
| [`competitive-analysis`](agents/research/competitive-analysis) | Compares competitors' positioning, strengths and weaknesses. | LLM |
| [`investment-thesis`](agents/research/investment-thesis) | Drafts a balanced investment thesis with risks and catalysts. | LLM |
| [`market-trend-summarizer`](agents/research/market-trend-summarizer) | Summarises market trends, drivers and implications. | LLM |
| [`news-aggregator`](agents/research/news-aggregator) | Groups news items into themes with short summaries. | LLM |
| [`paper-explainer`](agents/research/paper-explainer) | Explains an academic paper: problem, method, findings and limitations. | LLM |
| [`policy-summarizer`](agents/research/policy-summarizer) | Summarises a policy: obligations, scope and who is affected. | LLM |
| [`survey-insights`](agents/research/survey-insights) | Extracts themes, sentiment and insights from survey responses. | LLM |
| [`swot-analysis`](agents/research/swot-analysis) | Produces a SWOT analysis for a company or product. | LLM |
| [`video-summarizer`](agents/research/video-summarizer) | Summarises a video transcript into key points and takeaways. | LLM |
| [`web-research-synthesizer`](agents/research/web-research-synthesizer) | Synthesises research material into findings, evidence and open questions. | LLM |

### Writing & Content

| Agent | What it does | Type |
|---|---|---|
| [`blog-post-generator`](agents/writing/blog-post-generator) | Writes a structured blog post from a topic brief. | LLM |
| [`cover-letter-writer`](agents/writing/cover-letter-writer) | Writes a tailored cover letter from a resume and job description. | LLM |
| [`faq-generator`](agents/writing/faq-generator) | Generates an FAQ from product or policy content. | LLM |
| [`grammar-corrector`](agents/writing/grammar-corrector) | Fixes grammar, spelling and punctuation with minimal edits. | LLM |
| [`linkedin-post-ideas`](agents/writing/linkedin-post-ideas) | Generates LinkedIn post ideas with hooks and angles. | LLM |
| [`product-description-writer`](agents/writing/product-description-writer) | Writes product descriptions and feature bullets. | LLM |
| [`resume-optimizer`](agents/writing/resume-optimizer) | Tailors resume bullets and skills to a job description. | LLM |
| [`script-to-slides`](agents/writing/script-to-slides) | Converts a talk script into a slide-by-slide outline. | LLM |
| [`seo-keyword-expander`](agents/writing/seo-keyword-expander) | Expands a seed keyword into clusters by search intent. | LLM |
| [`tone-rewriter`](agents/writing/tone-rewriter) | Rewrites text in a requested tone while keeping its meaning. | LLM |

## What changed in v2

| Before | Now |
|---|---|
| 50 copies of the same script (≈4,000 lines), each with its own file handling | one tested framework + 50 declarative agent folders |
| `json.loads(reply)` crashed whenever the model added a code fence or text | JSON mode, tolerant parsing, schema validation and an automatic repair round |
| Two agents crashed on start: they read `guidelines.txt` / `job.txt`, but the files were `input.txt` / `jon.txt` | inputs are declared per agent and checked before any API call |
| Hard-coded `D:\Desktop\100_Ai_Agents\...` paths in 3 agents | paths relative to the repository; any file can be passed with `--input` |
| The blog agent overwrote its own input file (`blog.txt`) with its output | outputs go to `outputs/<agent>/` |
| Calendar resolver compared only neighbouring events (missed conflicts) | every overlapping pair is checked |
| Reminder agent silently returned nothing for past deadlines | overdue tasks are reported; `--as-of` sets the reference date |
| RAG agent re-embedded all notes on every run and asked for input interactively | cached embeddings, `--question`, citations, "not in my notes" fallback |
| No tests, no way to run without a paid API key | 73 tests, offline mock mode, CI on every push |
| Folders `1project` … `10project`, Arabic-named `.docx` files | descriptive slugs, categorised catalogue, `docs/notes.docx` |

## Development

```bash
pip install -r requirements-dev.txt
ruff check .
pytest -q
```

## License

[MIT](LICENSE) © WhisperVoidXAI
