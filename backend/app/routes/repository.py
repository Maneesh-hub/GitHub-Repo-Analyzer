import time
from fastapi import APIRouter
from backend.app.schemas.repository import RepositoryRequest
from backend.app.services.github_service import get_repository_data,get_repository_tree,analyze_repository_source
from backend.app.services.ai_service import generate_repository_summary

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

@router.post("/summary")
def summarize_repository(request: RepositoryRequest):

    route_start = time.perf_counter()

    # Step 1: Analyze repository

    analysis_start = time.perf_counter()

    repository_analysis = analyze_repository_source(
        str(request.url)
    )

    analysis_time = time.perf_counter() - analysis_start

    print(
        f"Repository analysis time: "
        f"{analysis_time:.2f} seconds"
    )

    # Step 2: Generate Gemini summary

    summary_start = time.perf_counter()

    summary = generate_repository_summary(
        repository_analysis
    )

    summary_time = time.perf_counter() - summary_start

    print(
        f"Gemini summary generation time: "
        f"{summary_time:.2f} seconds"
    )

    # Total execution time

    total_time = time.perf_counter() - route_start

    print(
        f"Total summary endpoint time: "
        f"{total_time:.2f} seconds"
    )

    return summary