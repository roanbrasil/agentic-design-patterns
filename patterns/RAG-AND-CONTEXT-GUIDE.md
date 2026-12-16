# RAG, GraphRAG, Chunking & Context Injection Guide

*How to choose between direct Context Injection, Vector RAG, Hybrid RAG, GraphRAG, and Agentic RAG — and how to design chunking strategies that actually hold up in production.*

---

![RAG & Context Strategy Decision Map — choosing between Context Injection, Vector/Hybrid RAG, GraphRAG, and Agentic RAG](../img/rag-decision-matrix.png)

---

## 1. First Question: Do You Even Need RAG?

Before standing up a vector database or knowledge graph, check whether simpler, more deterministic approaches solve the requirement better:

| Approach | When to Use | Benefits | Drawbacks |
|---|---|---|---|
| **Direct [Context Injection](integration/context/context-injection.md) (MCP Resource / Long Context)** | Small corpus (<30k tokens), live user/account record, single contract or PR diff, or prompt-cacheable reference manual | ✅ Zero indexing pipeline<br>✅ Zero chunk-boundary loss<br>✅ Fast to build & 100% fresh | ❌ Cost & latency scale with corpus size<br>❌ Attention degrades ("lost in the middle") on huge noisy dumps |
| **Deterministic SQL / API Tool ([Tool Provider](integration/context/tool-provider.md))** | Structured tabular queries, exact counts, financial totals, live inventory | ✅ 100% numerical accuracy<br>✅ Real-time consistency | ❌ Cannot answer unstructured prose/policy questions |
| **Vector RAG (Dense Embeddings)** | Large unstructured corpus (100s–millions of docs), semantic similarity ("find policies similar to X") | ✅ Scales to huge corpora<br>✅ Handles paraphrases & synonyms well | ❌ Misses exact IDs, error codes, SKUs, and acronyms<br>❌ Blind to multi-hop entity relationships |
| **Hybrid RAG (BM25 + Dense + Reranker)** *(Production Default)* | Almost any real enterprise knowledge base mixing prose + exact terms (product codes, legal clauses, error IDs) | ✅ Best precision/recall balance<br>✅ Reranker dramatically boosts top-$k$ relevance | ❌ Slightly higher latency (~50–150ms for rerank) and dual-index setup |
| **GraphRAG (Knowledge Graph + Vector)** | **Multi-hop relational questions** ("Which suppliers are indirectly exposed to sanctions via Tier-2 subsidiaries?") or **global corpus synthesis** ("What are the top themes across 50,000 incident reports?") | ✅ Traverses explicit entity-relation hops<br>✅ Excels at global sense-making & lineage | ❌ High indexing cost (LLM entity/edge extraction)<br>❌ Schema maintenance & entity-resolution complexity |
| **Agentic RAG** | Ambiguous, multi-source questions requiring query rewriting, iterative search, or combining SQL + Vector + Graph | ✅ Self-corrects poor first-pass retrieval<br>✅ Combines multiple data sources dynamically | ❌ Higher latency & token cost (multi-step loop)<br>❌ Needs strict step cap to prevent search loops |

> **Practical Rule of Thumb:** Start with **Context Injection** (if <30k tokens) → graduate to **Hybrid RAG (BM25 + Dense + Cross-Encoder Rerank)** as your default → add **GraphRAG** *only* when evals prove failures come from multi-hop entity relations or global corpus-wide synthesis.

---

## 2. Vector RAG vs. GraphRAG — Concrete Decision Checklist

Choose **Vector / Hybrid RAG** when:
- Answers live inside 1–5 localized passages ("What is our refund window for EU customers?").
- Documents update frequently and you need fast, cheap incremental indexing.
- Latency budget is tight (<1–2s end-to-end).

Choose **GraphRAG** (typically **Hybrid Vector + Graph**) when:
- Answering requires **connecting facts across 3+ separate documents** via shared entities (fraud rings, supply-chain risk, dependency impact analysis, biomedical literature).
- Users ask **global aggregation questions** ("Summarize recurring root causes across all Q3 post-mortems") where top-$k$ vector chunks only see a tiny local slice.
- You need **explicit provenance paths** (`Entity A → owns → Entity B → transacts_with → Entity C`) for compliance or audit.

---

## 3. Chunking Strategies Compared

Bad chunking is the #1 silent killer of RAG accuracy. Choose your chunker based on document structure:

| Strategy | How It Works | Best For | Benefits | Drawbacks |
|---|---|---|---|---|
| **Fixed-Size + Overlap** *(e.g., 512 tokens, 10–15% overlap)* | Slices text strictly by token count | Uniform plain prose, logs, transcripts | ✅ Simplest & fastest to implement | ❌ Cuts mid-sentence/mid-table; destroys section context |
| **Recursive / Structure-Aware** *(Markdown/HTML/AST)* | Splits along headings (`#`, `##`), paragraphs, code ASTs, or tables first | Tech docs, codebases, runbooks, legal contracts | ✅ Preserves logical units & code blocks<br>✅ Great default baseline | ❌ Section sizes vary wildly (very tiny or very huge sections) |
| **Semantic Chunking** | Splits where embedding cosine similarity between adjacent sentences drops | Long narrative reports, books, meeting transcripts | ✅ Keeps topically coherent thoughts together | ❌ Slower ingestion (embedding pass per sentence); sensitive to threshold tuning |
| **Parent-Child (Small-to-Big)** | Indexes small child chunks (128–256 tokens) for sharp retrieval, but injects the larger parent section (1k–2k tokens) into the prompt | Dense manuals, policies, API specs | ✅ High retrieval precision + rich generation context | ❌ Requires parent-ID lookup store; more prompt tokens per hit |
| **Contextual Retrieval** *(Anthropic)* | Prepends a short LLM-generated situating header to each chunk before embedding/BM25 (e.g., *"From Acme Q3 2026 SEC Filing, Revenue Risks section: ..."*) | Financial filings, multi-document enterprise wikis | ✅ Cuts retrieval failure rate dramatically (~49–67% with reranking)<br>✅ Fixes pronoun/context loss ("the company", "it") | ❌ One-time ingestion LLM cost (mitigated via prompt caching) |

### Production Chunking Defaults
1. **Always preserve metadata** on every chunk: `doc_id`, `section_path`, `updated_at`, `tenant_id`, `acl_roles`, and `trust_tier` (prevents cross-tenant leaks and **OWASP ASI06** memory poisoning).
2. **Never split Markdown tables or code blocks in half** — keep tables intact or serialize each row with its column headers.
3. **Always run retrieval evals independently of generation** (`Recall@k`, `MRR`, `NDCG`) before blaming the LLM!

---

## 4. Combining RAG with Context Engineering Patterns

- **[Context Injection](integration/context/context-injection.md):** Injects live structured state (user profile, permissions, current record) alongside retrieved chunks.
- **[Context Compaction & Handoff Filter](integration/context/context-compaction.md):** Prevents accumulated retrieved chunks from polluting multi-turn history.
- **[Progressive Skill & Tool Disclosure](integration/context/progressive-skill-disclosure.md):** Keeps tool schemas compact so more context budget stays available for grounded evidence.
- **[Layered Guardrails](integration/security/layered-guardrails.md):** Treats retrieved RAG chunks as **untrusted external data** (defending against indirect prompt injection / ASI01 & ASI06).

---

## References

- Anthropic (2024). *Introducing Contextual Retrieval.*
- Microsoft Research (2024). *From Local to Global: A Graph RAG Approach to Query-Focused Summarization.* arXiv:2404.16130.
- Agent-Driven Design. [RAG as a Harness Pattern](../agent-driven-design/patterns/rag/README.md).
- Gulli, A. (2025). *Agentic Design Patterns*, Chapter 14: Knowledge Retrieval (RAG).
