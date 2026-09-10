"""
FastAPI Server Entrypoint
=========================
Physics-Informed AI Digital Twin for Adaptive Robotic Welding Backend API Server.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.routes import router as api_router

app = FastAPI(
    title="Physics-Informed AI Digital Twin for Adaptive Robotic Welding API",
    description="Backend API for Thermo-Mechanical Simulation, PyTorch PINN Training & Inference, Adaptive Path Compensation, and Second-by-Second Telemetry.",
    version="2.0.0"
)

# Enable CORS for React/Vite frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API router under both /api prefix and root for maximum client compatibility
app.include_router(api_router, prefix="/api")
app.include_router(api_router)

@app.get("/")
def root():
    return {
        "message": "Physics-Informed AI Digital Twin API Server is running.",
        "documentation": "/docs",
        "health_check": "/api/health",
        "training_progress": "/api/pinn/training-progress"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
