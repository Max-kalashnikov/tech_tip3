from itertools import count
from threading import Lock

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.exceptions import CustomExceptionA, CustomExceptionB
from app.models import Product
from app.schemas import ErrorResponse, ProductOut, User, UserIn, UserOut, ValidationErrorResponse

app = FastAPI(title="KR4 FastAPI")

db: dict[int, dict] = {}
_id_seq = count(start=1)
_id_lock = Lock()


def next_user_id() -> int:
    with _id_lock:
        return next(_id_seq)


def reset_users_state() -> None:
    global _id_seq
    with _id_lock:
        db.clear()
        _id_seq = count(start=1)


@app.exception_handler(CustomExceptionA)
async def custom_exception_a_handler(_, exc: CustomExceptionA):
    print(f"CustomExceptionA: {exc.message}")
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(error_code=exc.error_code, message=exc.message).model_dump(),
    )


@app.exception_handler(CustomExceptionB)
async def custom_exception_b_handler(_, exc: CustomExceptionB):
    print(f"CustomExceptionB: {exc.message}")
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(error_code=exc.error_code, message=exc.message).model_dump(),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_, exc: RequestValidationError):
    print(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content=ValidationErrorResponse(
            message="Request validation failed",
            details=exc.errors(),
        ).model_dump(),
    )


@app.get("/")
async def root():
    return {"message": "KR4 FastAPI application is running"}


@app.get("/products", response_model=list[ProductOut])
def list_products(session: Session = Depends(get_db)):
    return session.scalars(select(Product).order_by(Product.id)).all()


@app.get("/custom-error-a", responses={400: {"model": ErrorResponse}})
async def trigger_custom_error_a(allowed: bool = False):
    if not allowed:
        raise CustomExceptionA()
    return {"message": "Operation A completed"}


@app.get("/custom-error-b/{resource_id}", responses={404: {"model": ErrorResponse}})
async def trigger_custom_error_b(resource_id: int):
    if resource_id != 1:
        raise CustomExceptionB()
    return {"id": resource_id, "name": "Existing resource"}


@app.post("/validate-user", response_model=User, responses={422: {"model": ValidationErrorResponse}})
async def validate_user(user: User):
    return user


@app.post("/users", response_model=UserOut, status_code=201)
def create_user(user: UserIn):
    user_id = next_user_id()
    db[user_id] = user.model_dump()
    return {"id": user_id, **db[user_id]}


@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int):
    if user_id not in db:
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": user_id, **db[user_id]}


@app.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int):
    if db.pop(user_id, None) is None:
        raise HTTPException(status_code=404, detail="User not found")
    return Response(status_code=204)
