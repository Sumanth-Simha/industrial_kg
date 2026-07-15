from fastapi import APIRouter
from api.models import QueryRequest
import time

router = APIRouter(prefix="/api")

# Import your GraphRAG function
from graph_rag.pipeline import answer_question

@router.post("/query")
def query(req: QueryRequest):

    start = time.time()

    result = answer_question(req.question)

    end = time.time()

    return {
        "question": req.question,
        "cypher": result["cypher"],
        "answer": result["answer"],
        "execution_time": round(end-start,2),
        "records": result["records"]
    }
@router.get("/health")
def health():

    return {
        "status":"healthy",
        "neo4j":True,
        "gemini":True
    }

from graph_rag.graph_connection import driver

@router.get("/stats")
def stats():

    with driver.session() as session:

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

@router.get("/examples")
def examples():

    return [
        "Show top 5 faulty machines",
        "Which asset has maximum downtime?",
        "Show maintenance history",
        "Most common failure type",
        "Top technicians"
    ]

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

class CypherRequest(BaseModel):
    query:str

@router.post("/cypher")
def execute(req:CypherRequest):

    with driver.session() as session:

        result=session.run(req.query)

        data=[record.data() for record in result]

    return data


history=[]

@router.post("/query")
def query(req:QueryRequest):

    start=time.time()

    result=answer_question(req.question)

    end=time.time()

    history.append({
        "question":req.question,
        "answer":result["answer"]
    })

    return {
        "question":req.question,
        "cypher":result["cypher"],
        "answer":result["answer"],
        "execution_time":round(end-start,2),
        "records":result["records"]
    }


@router.get("/history")
def get_history():

    return history


query_count=0
total_time=0

@router.post("/query")
def query(req:QueryRequest):

    global query_count,total_time

    start=time.time()

    result=answer_question(req.question)

    elapsed=time.time()-start

    query_count+=1
    total_time+=elapsed

    return {
        "question":req.question,
        "cypher":result["cypher"],
        "answer":result["answer"],
        "execution_time":elapsed,
        "records":result["records"]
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