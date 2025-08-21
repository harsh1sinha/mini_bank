from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os

from . import models, database
from .auth import router as auth_router
from .transactions import router as txn_router

# initialize app
app = FastAPI()

# setup templates & static files
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

# create tables in DB
models.Base.metadata.create_all(bind=database.engine)

# include routers
app.include_router(auth_router)
app.include_router(txn_router)

# landing page
@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "title": "Mini Banking App"}
    )
