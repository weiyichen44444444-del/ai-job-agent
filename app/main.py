from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.agent import router as agent_router


app = FastAPI(title="AI Agent Job Match Assistant")
BASE_DIR = Path(__file__).resolve().parent


app.include_router(agent_router)
app.mount("/static", StaticFiles(directory=BASE_DIR / "web"), name="static")


@app.get("/")
def read_root():
    return FileResponse(BASE_DIR / "web" / "index.html")
