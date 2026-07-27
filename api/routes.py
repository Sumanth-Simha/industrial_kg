from fastapi import APIRouter
from api.models import QueryRequest
import time

router = APIRouter(prefix="/api")

# Import your GraphRAG function
from graph_rag.pipeline import GraphRAGPipeline

pipeline = GraphRAGPipeline()



@router.get("/health")
def health():

    return {
        "status":"healthy",
        "neo4j":True,
        "gemini":True
    }
'''
from graph_rag.graph_connection import _ensure_driver

@router.get("/stats")
def stats():

    with _ensure_driver().session() as session:

        nodes=session.run(
            "MATCH (n) RETURN count(n) as c"
        ).single()["c"]

        rels=session.run(
            "MATCH ()-[r]->() RETURN count(r) as c"
        ).single()["c"]

    return {
        "nodes":nodes,
        "relationships":rels
    }

'''

@router.get("/examples")
def examples():

    return [
        "Show top 5 faulty machines",
        "Which asset has maximum downtime?",
        "Show maintenance history",
        "Most common failure type",
        "Top technicians"
    ]   

from pydantic import BaseModel
'''
class CypherRequest(BaseModel):
    query:str

@router.post("/cypher")
def execute(req:CypherRequest):

    with _ensure_driver().session() as session:

        result=session.run(req.query)

        data=[record.data() for record in result]

    return data'''


history=[]


@router.get("/history")
def get_history():

    return history


query_count = 0
total_time = 0
history = []

@router.post("/query")
def query(req: QueryRequest):

    global query_count, total_time

    start = time.time()

    result = pipeline.answer(req.question)

    elapsed = time.time() - start

    query_count += 1
    total_time += elapsed

    history.append({
        "question": req.question,
        "answer": result["answer"]
    })

    return {
        "question": req.question,
        "cypher": result["generated_cypher"],
        "answer": result["answer"],
        "execution_time": round(elapsed, 2),
        "records": result["graph_results"]["records"]
    }

@router.get("/metrics")
def metrics():

    return {
        "total_queries":query_count,
        "average_response_time":round(
            total_time/max(query_count,1),2
        )
    }

from fastapi import UploadFile, File

@router.post("/upload")
async def upload(file:UploadFile=File(...)):

    path=f"uploads/{file.filename}"

    with open(path,"wb") as f:
        f.write(await file.read())

    return {
        "message":"Uploaded",
        "filename":file.filename
    }