
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes.dashboard import router as dashboard_router

app = FastAPI(
    title="LMIS - Labour Market Intelligence System",
    description=(
        "APIs for labour-market demand forecasting, "
        "skill-gap analysis and training-planning insights."
    ),
    version="1.0.0"
)

# Allow the React development server to access this backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def home():
    return {
        "message": "LMIS API is running",
        "documentation": "/docs"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "project": "LMIS",
        "data_type": "SYNTHETIC"
    }


app.include_router(dashboard_router, prefix="/api")
