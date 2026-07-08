from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import SmartHomePlanCreate, SmartHomePlanModel
from UserService import UserService

Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_timestamp():
    return datetime.now(timezone.utc).isoformat()

def response(status_code: int, message: str, error, data, path: str):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": get_timestamp()
    }

def smart_home_plan_data(plan: SmartHomePlanModel):
    return {
        "id": plan.id,
        "plan_code": plan.plan_code,
        "plan_name": plan.plan_name,
        "device_quantity": plan.device_quantity,
        "price": plan.price
    }

@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    error_name = {
        400: "Bad Request",
        404: "Not Found"
    }.get(exc.status_code, "Error")

    return JSONResponse(
        status_code=exc.status_code,
        content=response(
            exc.status_code,
            exc.detail,
            error_name,
            None,
            request.url.path
        )
    )

@app.post("/smart-home-plans", status_code=status.HTTP_201_CREATED)
def create_smart_home_plan(plan: SmartHomePlanCreate, request: Request, db: Session = Depends(get_db)):
    new_plan = UserService.create_smart_home_plan(db, plan)

    return response(
        status.HTTP_201_CREATED,
        "Thêm gói thiết bị thành công",
        None,
        smart_home_plan_data(new_plan),
        request.url.path
    )

@app.get("/smart-home-plans", status_code=status.HTTP_200_OK)
def get_smart_home_plans(request: Request, db: Session = Depends(get_db)):
    plans = UserService.get_all_smart_home_plans(db)

    return response(
        status.HTTP_200_OK,
        "Lấy danh sách thành công",
        None,
        [smart_home_plan_data(plan) for plan in plans],
        request.url.path
    )

@app.get("/smart-home-plans/{plan_id}", status_code=status.HTTP_200_OK)
def get_smart_home_plan_detail(plan_id: int, request: Request, db: Session = Depends(get_db)):
    plan = UserService.get_smart_home_plan_by_id(db, plan_id)

    return response(
        status.HTTP_200_OK,
        "Lấy chi tiết thành công",
        None,
        smart_home_plan_data(plan),
        request.url.path
    )
