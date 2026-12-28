import time
from concurrent.futures import ThreadPoolExecutor
from backend.app.services.code_analyzer import analyze_python_file
from pathlib import Path    # Path --> Used to identify file extensions and work with paths.
from urllib.parse import quote    # quote --> used to URL-encode the default branch name when constructing the GitHub API endpoint.(For example, a branch name containing special characters or slashes needs proper URL).
import requests
from urllib.parse import urlparse
from fastapi import HTTPException

GITHUB_API="https://api.github.com"

def extract_repository_details(url:str):
    parsed_url=urlparse(str(url))       # urlparse() is used to extract the repo owner and repo name from the URL.

    if parsed_url.netloc.lower() not in ["github.com","www.github.com"]:
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid Github Repository URL."
            )

    parts=parsed_url.path.strip("/").split("/")

    if len(parts)!=2 or not all(parts):
        raise HTTPException(
            status_code=400,
            detail="Invalid repository URL. Expected owner/repository."
        )
    owner,repo=parts

    if repo.endswith(".git"):
        repo=repo[:-4]

    return owner,repo

def get_repository_data(url:str):
        owner,repo=extract_repository_details(url)
        headers={"Accept":"application/vnd.github+json"}
        repository_endpoint=f"{GITHUB_API}/repos/{owner}/{repo}"

        response=requests.get(
            repository_endpoint,
            headers=headers,
            timeout=15                  # If github does not respond,then the request will time out in 15s,so that our backend wouldn't wait indefinitely.
        )

        if response.status_code==404:   # 404==>repo not found.
            raise HTTPException(
                status_code=404,
                detail="Respository not found."
            )

        if response.status_code==403:    # 403==>Access denied or API limit reached.
                    raise HTTPException(
                        status_code=429,
                        detail="Github API rate limit reached or acess denied."
                    )

        if not response.ok:
             raise HTTPException(
                  status_code=502,        # 5xx==>Server-side error.
                  detail="Unable to retrieve repository information from GitHub." 
             )

        data=response.json()

        contents_endpoint=f"{repository_endpoint}/contents"

        contents_response=requests.get(
             contents_endpoint,
             headers=headers,
             timeout=15
        )

        if not contents_response.ok:
             raise HTTPException(
                  status_code=502,
                  detail="Unable to retrieve repository contents."
             )

        contents=contents_response.json()

        return {
        "name": data["name"],
        "owner": data["owner"]["login"],
        "description": data["description"],
        "language": data["language"],
        "stars": data["stargazers_count"],
        "forks": data["forks_count"],
        "open_issues": data["open_issues_count"],
        "default_branch": data["default_branch"],
        "url": data["html_url"],
        "contents": [
            {
                "name": item["name"],
                "type": item["type"],
                "path": item["path"]
            }
            for item in contents
        ]
    }

def get_repository_tree(url: str):

    owner, repo = extract_repository_details(url)

    headers = {
        "Accept": "application/vnd.github+json"
    }

    repository_endpoint = f"{GITHUB_API}/repos/{owner}/{repo}"

    response = requests.get(
        repository_endpoint,
        headers=headers,
        timeout=15
    )

    if response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="Repository not found."
        )

    if response.status_code == 403:
        raise HTTPException(
            status_code=429,
            detail="GitHub API rate limit reached or access denied."
        )

    if not response.ok:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve repository information."
        )

    repository_data = response.json()

    default_branch = repository_data["default_branch"]

    encoded_branch = quote(default_branch, safe="")

    tree_endpoint = (
        f"{repository_endpoint}/git/trees/{encoded_branch}"
    )

    tree_response=requests.get(
        tree_endpoint,
        headers=headers,
        params={"recursive": "1"},
        timeout=30
    )

    if tree_response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="Repository tree not found."
        )

    if tree_response.status_code == 403:
        raise HTTPException(
            status_code=429,
            detail="GitHub API rate limit reached or access denied."
        )

    if not tree_response.ok:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve repository tree."
        )

    tree_data = tree_response.json()

    files = []
    directories = []

    language_extensions = {
        ".py": "Python",
        ".js": "JavaScript",
        ".jsx": "JavaScript",
        ".ts": "TypeScript",
        ".tsx": "TypeScript",
        ".java": "Java",
        ".cpp": "C++",
        ".c": "C",
        ".h": "C/C++ Header",
        ".cs": "C#",
        ".go": "Go",
        ".rs": "Rust",
        ".php": "PHP",
        ".rb": "Ruby",
        ".swift": "Swift",
        ".kt": "Kotlin",
        ".html": "HTML",
        ".css": "CSS",
        ".json": "JSON",
        ".md": "Markdown",
        ".sql": "SQL"
    }

    for item in tree_data["tree"]:

        path = item["path"]

        if item["type"] == "tree":

            directories.append({
                "name": Path(path).name,
                "path": path
            })

        elif item["type"] == "blob":

            extension = Path(path).suffix.lower()

            language = language_extensions.get(
                extension,
                "Other"
            )

            files.append({
                "name": Path(path).name,
                "path": path,
                "extension": extension or None,
                "language": language,
                "size": item.get("size")
            })

    language_counts = {}

    for file in files:

        language = file["language"]

        language_counts[language] = (
            language_counts.get(language, 0) + 1
        )

    return {
        "repository": repository_data["full_name"],
        "default_branch": default_branch,
        "total_files": len(files),
        "total_directories": len(directories),
        "languages": language_counts,
        "files": files,
        "directories": directories,
        "truncated": tree_data["truncated"]
    }

def analyze_repository_source(url: str):

    total_start=time.perf_counter()

    owner, repo = extract_repository_details(url)

    headers = {
        "Accept": "application/vnd.github+json"
    }

    repository_endpoint=f"{GITHUB_API}/repos/{owner}/{repo}"

    repository_start=time.perf_counter()

    response=requests.get(
        repository_endpoint,
        headers=headers,
        timeout=15
    )

    print(f"Repository information: "f"{time.perf_counter()-repository_start:.2f} seconds")

    if response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="Repository not found."
        )

    if response.status_code == 403:
        raise HTTPException(
            status_code=429,
            detail="GitHub API rate limit reached or access denied."
        )

    if not response.ok:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve repository information."
        )

    repository_data = response.json()

    default_branch = repository_data["default_branch"]

    tree_endpoint = (
        f"{repository_endpoint}/git/trees/{quote(default_branch, safe='')}"
    )

    tree_start=time.perf_counter()

    tree_response = requests.get(
        tree_endpoint,
        headers=headers,
        params={"recursive": "1"},
        timeout=30
    )

    print(f"Repository tree: "f"{time.perf_counter()-tree_start:.2f} seconds")

    if not tree_response.ok:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve repository tree."
        )

    json_start = time.perf_counter()

    tree_data = tree_response.json()

    print(
    f"Tree JSON parsing: "
    f"{time.perf_counter() - json_start:.2f} seconds"
    )

    print(
    f"Total tree entries: {len(tree_data['tree'])}"
    )    

    if tree_data.get("truncated"):
        raise HTTPException(
            status_code=422,
            detail="Repository tree is too large for complete analysis."
        )

    supported_extensions = {
        ".py",
        ".js",
        ".jsx",
        ".ts",
        ".tsx",
        ".java",
        ".cpp",
        ".c",
        ".go",
        ".rs"
    }

    ignored_directories = {
        ".git",
        ".venv",
        "venv",
        "node_modules",
        "__pycache__",
        "dist",
        "build"
    }

    max_files = 30
    max_file_size = 200000

    selected_files = []
    skipped_files = []

    selection_start = time.perf_counter()    

    for item in tree_data["tree"]:

        if item["type"] != "blob":
            continue

        file_path = item["path"]

        path_parts = Path(file_path).parts

        if any(
            directory in ignored_directories
            for directory in path_parts
        ):
            continue

        extension = Path(file_path).suffix.lower()

        if extension not in supported_extensions:
            continue

        if item.get("size", 0) > max_file_size:
            skipped_files.append({
                "file": file_path,
                "reason": "File exceeds size limit"
            })
            continue

        if len(selected_files) >= max_files:
            skipped_files.append({
                "file": file_path,
                "reason": "Maximum file analysis limit reached"
            })
            continue

        selected_files.append({
            "path": file_path,
            "extension": extension
        })

    print(f"File selection: "f"{time.perf_counter()-selection_start:.2f} seconds")

    print(f"Selected files: {len(selected_files)}")
    print(f"Skipped files: {len(skipped_files)}")

    def analyze_file(file_info):

        file_path = file_info["path"]
        extension = file_info["extension"]

        encoded_path = quote(file_path, safe="/")

        raw_url = (
            f"https://raw.githubusercontent.com/"
            f"{owner}/{repo}/{quote(default_branch, safe='')}/{encoded_path}"
        )

        try:

            file_response = requests.get(
                raw_url,
                timeout=10
            )

            file_response.raise_for_status()

            if len(file_response.content) > max_file_size:
                return None, {
                    "file": file_path,
                    "reason": "Downloaded file exceeds size limit"
                }

            source_code = file_response.content.decode("utf-8")

            if extension == ".py":

                analysis = analyze_python_file(
                    source_code,
                    file_path
                )

            else:

                analysis = {
                    "file": file_path,
                    "language": extension,
                    "status": "retrieved",
                    "total_lines": len(source_code.splitlines()),
                    "message": "Detailed language-specific analysis not implemented yet."
                }

            return analysis, None

        except (
            requests.RequestException,
            UnicodeDecodeError
        ) as error:

            return None, {
                "file": file_path,
                "reason": str(error)
            }

    analyzed_files = []

    file_analysis_start=time.perf_counter()

    with ThreadPoolExecutor(max_workers=8) as executor:

        results=executor.map(
            analyze_file,
            selected_files
        )

        for analysis, error in results:

            if analysis is not None:
                analyzed_files.append(analysis)

            if error is not None:
                skipped_files.append(error)

    print(f"File fetching and analysis: "f"{time.perf_counter()-file_analysis_start:.2f} seconds")   

    print(f"Total execution time: "f"{time.perf_counter()-total_start:.2f} seconds")
    
    return {
        "repository": repository_data["full_name"],
        "default_branch": default_branch,
        "total_analyzed_files": len(analyzed_files),
        "total_skipped_files": len(skipped_files),
        "files": analyzed_files,
        "skipped_files": skipped_files
    }