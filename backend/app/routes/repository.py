import time
from fastapi import APIRouter
from backend.app.schemas.repository import RepositoryRequest
from backend.app.services.github_service import get_repository_data,get_repository_tree,analyze_repository_source

router=APIRouter()     # APIRouter() allows us to organize API endpoints separately from our main application.

@router.post("/analyze")
def analyze_repository(request:RepositoryRequest):
    repository_data=get_repository_data(
        str(request.url)
    )

    return repository_data

@router.post("/tree")
def explore_repository(request:RepositoryRequest):
    repository_tree=get_repository_tree(
        str(request.url)
    )

    return repository_tree

@router.post("/code-analysis")
def analyze_repository_code(request:RepositoryRequest):

    route_start=time.perf_counter()

    analysis_result=analyze_repository_source(
        str(request.url)
    )

    print(f"Route execution time:"f"{time.perf_counter()-route_start:.2f}seconds" )

    return analysis_result