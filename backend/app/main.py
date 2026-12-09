from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="DG DRIVE API",
    version="0.1.0",
    description="Private self-hosted cloud storage API",
)

# Restrict origins to the production domain before deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

@app.get("/health", tags=["system"])
def health():
    return {"service": "dg-drive-api", "status": "ok", "version": "0.1.0"}

@app.get("/api/v1")
def api_root():
    return {
        "name": "DG DRIVE",
        "api_version": "v1",
        "phase": 1,
        "message": "Scaffold active. Authentication and file APIs are planned for later phases.",
    }
