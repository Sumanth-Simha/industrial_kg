# GraphRAG for Industrial Maintenance

This package adds a production-oriented GraphRAG layer on top of the existing Industrial Knowledge Graph.

It does not modify the Neo4j schema, preprocessing, or loaders. It only provides a reusable retrieval and answer-generation pipeline for maintenance questions.

## Architecture

```mermaid
flowchart LR
    Q[User Question] --> C[Cypher Generator]
    C --> V[Query Validator]
    V --> R[Neo4j Retriever]
    R --> A[Answer Generator]
    A --> O[Structured JSON Response]
```

## Folder Structure

- `config.py`: Neo4j, LLM, and schema settings
- `graph_connection.py`: singleton Neo4j client with pooling and retry support
- `graph_retriever.py`: typed retrieval helpers and generic Cypher execution
- `cypher_generator.py`: prompt-driven Cypher generation with safe fallbacks
- `prompt_templates.py`: production-grade prompts and few-shot examples
- `answer_generator.py`: final answer synthesis
- `pipeline.py`: end-to-end orchestration
- `query_validator.py`: read-only Cypher validation against the known schema
- `examples.py`: maintenance question examples

## Execution Flow

1. The pipeline receives a natural-language maintenance question.
2. The Cypher generator produces a read-only Cypher query.
3. The validator checks the query against the known graph schema and blocks writes.
4. The retriever executes the query against Neo4j.
5. The answer generator turns the graph evidence into a professional response.
6. The pipeline returns a JSON-compatible object with the query, graph results, answer, and execution time.

## Security

The validator rejects write-oriented operations such as `CREATE`, `MERGE`, `DELETE`, `SET`, `REMOVE`, `DROP`, and `CALL dbms`.

Generated queries are expected to be read-only and limited to the graph schema defined in `config.py`.

## Environment Variables

Neo4j:

- `NEO4J_URI`
- `NEO4J_USER`
- `NEO4J_PASSWORD`
- `NEO4J_DATABASE`

LLM:

- `GRAPH_RAG_LLM_PROVIDER`
- `GRAPH_RAG_LLM_BASE_URL`
- `GRAPH_RAG_LLM_API_KEY`
- `GRAPH_RAG_LLM_MODEL`
- `GRAPH_RAG_LLM_TEMPERATURE`
- `GRAPH_RAG_LLM_MAX_TOKENS`
- `GRAPH_RAG_LLM_TIMEOUT_SECONDS`
- `GRAPH_RAG_LLM_RETRY_COUNT`

## Example Usage

```python
from graph_rag import GraphRAGPipeline

pipeline = GraphRAGPipeline()
response = pipeline.answer("Which machine has the highest number of faults?")
print(response["answer"])
```

## Limitations

- Answer quality depends on the configured LLM.
- The fallback query generator covers common maintenance intents, but the LLM path is recommended for broader question coverage.
- The validator is intentionally conservative and prefers safety over permissiveness.
