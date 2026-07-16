from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models.departments import Department
from models.students import Student
from models.courses import Course
from models.enrollments import Enrollment
from schemas import EnrollmentCreate

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/students/{student_id}")
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return {
        "id": student.id,
        "full_name": student.full_name,
        "status": student.status,
        "department": {
            "id": student.department.id,
            "name": student.department.name
        },
        "courses": [
            {
                "id": enrollment.course.id,
                "name": enrollment.course.name,
                "status": enrollment.course.status
            }
            for enrollment in student.enrollments
        ]
    }

@app.post("/enrollments", status_code=status.HTTP_201_CREATED)
def create_enrollment(data: EnrollmentCreate, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == data.student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    if student.status != "ACTIVE":
        raise HTTPException(status_code=400, detail="Student is not ACTIVE")
    course = db.query(Course).filter(Course.id == data.course_id).first()
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    if course.status != "OPEN":
        raise HTTPException(status_code=400, detail="Course is CLOSED")
    enrollment = db.query(Enrollment).filter(Enrollment.student_id == data.student_id, Enrollment.course_id == data.course_id).first()
    if enrollment:
        raise HTTPException(status_code=400, detail="Student already enrolled")
    new_enrollment = Enrollment(student_id=data.student_id, course_id=data.course_id)
    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)
    return {
        "message": "Enrollment created successfully",
        "enrollment": new_enrollment
    }