import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv(Path(__file__).with_name(".env"))

app = FastAPI()

VERSION = os.environ.get("VERSION")


@app.get("/version")
def version():
    return {"version": VERSION}


@app.get("/healthz")
def get_health():
    return {"status": "ok"}
