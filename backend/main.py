
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes.exhibit_routes import router as exhibit_router


app = FastAPI(
    title="Future Museum API",
    description="Multi-agent museum exhibit analysis and correction API",
    version="1.0.0"
)


# Allow requests from the Vite frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {
        "success": True,
        "message": "Future Museum API is running."
    }


app.include_router(exhibit_router)
