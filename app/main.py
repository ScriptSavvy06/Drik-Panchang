from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import health, panchang

app = FastAPI(
    title="Panchang Backend API",
    description="Deterministic and highly accurate Panchang calculations using Swiss Ephemeris.",
    version="1.0.0",
)

# Set up CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/v1", tags=["health"])
app.include_router(panchang.router, prefix="/v1", tags=["panchang"])

@app.get("/")
def read_root():
    return {"message": "Welcome to the Panchang Backend API. Visit /docs for documentation."}
