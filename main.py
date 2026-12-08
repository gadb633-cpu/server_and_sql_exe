import logging
from fastapi import FastAPI, Request,HTTPException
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

class Student(BaseModel):
    id:int
    name:str
    grade:int
    age:int

students = [{"id":1,"name":"gad","grade":100,"age":52},
            {"id":2,"name":"yossi","grade":95,"age":45},
            {"id":3,"name":"moishi","grade":90,"age":32},]

@app.get("/students/stats")
async def students_stats():
    total_age = 0
    for student in students:
        total_age = total_age + student["age"]
    return {"num students": len(students), "avg": round(total_age / len(students), 1)}

@app.get("/students")
async def list_students(city: str = None):
    if city is None:
        return students
    result = []
    for student in students:
        if student["city"] == city:
            result.append(student)
    return result

@app.get("/students")
async def get_student():
    return students

@app.post("/student/add")
async def add_student(student:Student):
    students.append(student.__dict__)
    return "ok"
    
@app.put("/student/update/{id}")
async def update_student(grade:int,id:int):
    for s in students:
        if s["id"] == id:
            s["grade"] = grade
            return "update"
    raise HTTPException(status_code=404, detail="student not found")    

@app.delete("/student/delete/{id}")
async def delete_student(id:int):
    for s in students:
        if s["id"] == id:
            students.remove(s)
            return "delete"   
    raise HTTPException(status_code=404, detail="student not found")    