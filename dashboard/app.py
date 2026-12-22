
from fastapi import FastAPI

app = FastAPI(
    title="EcoBreeze Dashboard",
    description="EcoBreeze server dashboard",
    version="1.0.0"
)


@app.get("/")
async def home():
    return {
        "message": "Welcome to EcoBreeze Dashboard!",
        "status": "online"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
