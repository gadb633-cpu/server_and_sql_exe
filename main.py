import logging
from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware
from pydantic import BaseModel

logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI()

class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host
        method = request.method
        url = request.url.path

        logger.info(f"Request: {method} {url} from {client_ip}")

        response = await call_next(request)

        status_code = response.status_code
        logger.info(f"Response: {method} {url} returned {status_code} to {client_ip}")

        return response

app.add_middleware(LoggingMiddleware)

app = FastAPI()

class Student(BaseModel):
    id:int
    name:str
    grade:int

students = [{"id":1,"name":"gad","grade":100},
            {"id":2,"name":"yossi","grade":95},
            {"id":3,"name":"moishi","grade":90},]

@app.get("/students")
def get_student():
    return students

@app.post("/student/add")
def add_student(student:Student):
    students.append(student)
    return "ok"
    
@app.put("/student/update/{id}")
def update_student(grade:int,id:int):
    for s in students:
        if s["id"] == id:
            s["grade"] = grade
    return "update"

@app.delete("/student/delete/{id}")
def delete_student(id:int):
    for s in students:
        if s["id"] == id:
            students.remove(s)
    return "delete"   