from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import json
import os

app = FastAPI(title="Courses API")

DATA_FILE = "courses.json"

def load_courses():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_courses(courses):
    with open(DATA_FILE, "w") as f:
        json.dump(courses, f, indent=2)

class Course(BaseModel):
    id: Optional[int] = None
    name: str
    professor: str
    credits: int

@app.get("/")
def root():
    return {"message": "Courses API is running. Visit /docs or /courses"}

@app.get("/courses", response_model=List[Course])
def get_courses():
    return load_courses()

@app.post("/courses", response_model=Course)
def create_course(course: Course):
    courses = load_courses()
    course.id = (max([c["id"] for c in courses], default=0) + 1)
    courses.append(course.dict())
    save_courses(courses)
    return course

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    courses = load_courses()
    new_courses = [c for c in courses if c["id"] != course_id]
    if len(new_courses) == len(courses):
        raise HTTPException(status_code=404, detail="Course not found")
    save_courses(new_courses)
    return {"message": f"Course {course_id} deleted"}
