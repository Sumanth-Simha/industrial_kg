from __future__ import annotations

import time

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from api.models import QueryRequest
from graph_rag.graph_connection import GraphConnection
from graph_rag.pipeline import GraphRAGPipeline

router = APIRouter(prefix="/api")
history: list[dict[str, str]] = []
query_count = 0
total_time = 0.0
pipeline: GraphRAGPipeline | None = None
graph_connection: GraphConnection | None = None


class CypherRequest(BaseModel):
    query: str


def get_pipeline() -> GraphRAGPipeline:
    global pipeline

    if pipeline is None:
        pipeline = GraphRAGPipeline()

    return pipeline


def get_graph_connection() -> GraphConnection:
    global graph_connection

    if graph_connection is None:
        graph_connection = GraphConnection()

    return graph_connection


@router.post("/query")
def query(req: QueryRequest):
    global query_count, total_time

    start = time.perf_counter()
    try:
        result = get_pipeline().answer(req.question)
    except TimeoutError as exc:
        raise HTTPException(
            status_code=504,
            detail="The knowledge-graph request timed out. Please try again.",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"The knowledge-graph request failed: {exc}",
        ) from exc
    elapsed = time.perf_counter() - start

    query_count += 1
    total_time += elapsed
    history.append({"question": req.question, "answer": result["answer"]})

    return {
        "question": req.question,
        "cypher": result["generated_cypher"],
        "answer": result["answer"],
        "execution_time": round(elapsed, 2),
        "records": result["graph_results"].get("records", []),
    }


@router.get("/health")
def health():
    return {
        "status": "healthy",
        "neo4j": True,
        "gemini": True,
    }


@router.get("/stats")
def stats():
    try:
        connection = get_graph_connection()

        def count_nodes(tx):
            return tx.run("MATCH (n) RETURN count(n) as c").single()["c"]

        def count_relationships(tx):
            return tx.run("MATCH ()-[r]->() RETURN count(r) as c").single()["c"]

        nodes = connection.execute_read(count_nodes)
        rels = connection.execute_read(count_relationships)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Neo4j is unavailable: {exc}",
        ) from exc

    return {
        "nodes": nodes,
        "relationships": rels,
    }


@router.get("/examples")
def examples():
    return [
        "Show top 5 faulty machines",
        "Which asset has maximum downtime?",
        "Show maintenance history",
        "Most common failure type",
        "Top technicians",
    ]


@router.post("/cypher")
def execute(req: CypherRequest):
    connection = get_graph_connection()

    def run_cypher(tx):
        return [record.data() for record in tx.run(req.query)]

    data = connection.execute_read(run_cypher)

    return data


@router.get("/history")
def get_history():
    return history


@router.get("/metrics")
def metrics():
    return {
        "total_queries": query_count,
        "average_response_time": round(total_time / max(query_count, 1), 2),
    }


@router.post("/upload")
async def upload(file: UploadFile = File(...)):
    path = f"uploads/{file.filename}"

    with open(path, "wb") as f:
        f.write(await file.read())

    return {
        "message": "Uploaded",
        "filename": file.filename,
    }
