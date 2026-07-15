from fastapi import FastAPI
from api.routes import router

app = FastAPI(
    title="Knowledge Graph API",
    version="1.0",
    description="GraphRAG REST API"
)

app.include_router(router)

@app.get("/")
def root():
    return {
        "message": "Knowledge Graph API Running"
    }