from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from sqlalchemy import text
from app.core.logger import setup_logging
from app.core.config import APP_NAME
from app.core.database import engine
from app.core.exceptions import SDMSException

from app.core.exception_handlers import (
    sdms_exception_handler,
    validation_exception_handler,
    http_exception_handler,
    global_exception_handler
)

setup_logging()

app = FastAPI(title=APP_NAME)



app.add_exception_handler(
    SDMSException,
    sdms_exception_handler
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)

app.add_exception_handler(
    HTTPException,
    http_exception_handler
)

app.add_exception_handler(
    Exception,
    global_exception_handler
)


@app.get("/")
def home():
    return {"message": "Welcome to SmartLogi API"}


@app.get("/health")
def health():

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {"database": "connected"}