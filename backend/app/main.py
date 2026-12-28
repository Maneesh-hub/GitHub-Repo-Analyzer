from fastapi import FastAPI
from backend.app.routes.repository import router as repository_router

app=FastAPI(
    title="Github Repo Analyzer",
    description="An AI-powered GitHub repository analysis tool",
    version="1.0.0"
    )

@app.get("/")
def home():
    return {
        "message":"Github Repo Analyzer is running"
        }

app.include_router(        # It registers the endpoints defined in repository.py with our main FASTAPI application.
    repository_router,
    prefix="/api/repository",
    tags=["Repository Analysis"]
)