# GitHub Repo Analyzer

A Python-based application that analyzes GitHub repositories and extracts useful information about their structure, programming languages, and source code.

## Current Features

- GitHub repository information extraction.
- Repository file-tree analysis.
- Programming language identification.
- Python source code analysis using AST.
- Function and class identification.
- Import extraction.
- Source file retrieval from GitHub repositories.

## Tech Stack

- Python
- FastAPI
- GitHub REST API
- Requests
- Python AST

## Project Structure

```text
backend/
└── app/
    ├── routes/
    ├── schemas/
    ├── services/
    └── main.py

requirements.txt
README.MD
.gitignore
```

## Project Status

Currently under active development. More analysis capabilities and performance improvements will be added in upcoming updates.

## Running Locally

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Start the FastAPI server:

```bash
uvicorn backend.app.main:app --reload
```

5. Open the API documentation:

```text
http://127.0.0.1:8000/docs
```