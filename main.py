from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from database import SessionLocal, engine
from models import Student as StudentModel
from database import Base

# Create the database tables
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Database Session
db = SessionLocal()


# -----------------------------
# Pydantic Model
# -----------------------------
class Student(BaseModel):
    id: int
    name: str
    age: int
    course: str
    marks: float


# -----------------------------
# Home API
# -----------------------------
@app.get("/")
def home():
    return {"message": "Welcome to Student Management API"}


# -----------------------------
# Add Student
# -----------------------------
@app.post("/students")
def add_student(student: Student):

    existing_student = db.query(StudentModel).filter(StudentModel.id == student.id).first()

    if existing_student:
        raise HTTPException(status_code=400, detail="Student ID already exists")

    new_student = StudentModel(
        id=student.id,
        name=student.name,
        age=student.age,
        course=student.course,
        marks=student.marks
    )

    db.add(new_student)
    db.commit()

    return {
        "message": "Student added successfully"
    }


# -----------------------------
# Get All Students
# -----------------------------
@app.get("/students")
def get_all_students():

    students = db.query(StudentModel).all()

    return students


# -----------------------------
# Get Student By ID
# -----------------------------
@app.get("/students/{student_id}")
def get_student(student_id: int):

    student = db.query(StudentModel).filter(StudentModel.id == student_id).first()

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    return student


# -----------------------------
# Update Student
# -----------------------------
@app.put("/students/{student_id}")
def update_student(student_id: int, updated_student: Student):

    student = db.query(StudentModel).filter(StudentModel.id == student_id).first()

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    student.name = updated_student.name
    student.age = updated_student.age
    student.course = updated_student.course
    student.marks = updated_student.marks

    db.commit()

    return {
        "message": "Student updated successfully"
    }


# -----------------------------
# Delete Student
# -----------------------------
@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    student = db.query(StudentModel).filter(StudentModel.id == student_id).first()

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()

    return {
        "message": "Student deleted successfully"
    }


# -----------------------------
# Search Student
# -----------------------------
@app.get("/search")
def search_student(name: str):

    students = db.query(StudentModel).filter(StudentModel.name == name).all()

    if len(students) == 0:
        raise HTTPException(status_code=404, detail="Student not found")

    return students


# -----------------------------
# Average Marks
# -----------------------------
@app.get("/average")
def average_marks():

    students = db.query(StudentModel).all()

    if len(students) == 0:
        return {"Average Marks": 0}

    total = 0

    for student in students:
        total += student.marks

    average = total / len(students)

    return {
        "Average Marks": average
    }


# -----------------------------
# Top Students
# -----------------------------
@app.get("/top-students")
def top_students():

    students = db.query(StudentModel).all()

    top = []

    for student in students:
        if student.marks >= 75:
            top.append(student)

    return top