from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class Course(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    duration: int = Field(..., gt=0)
    fee: int = Field(..., ge=0)

@app.get("/courses")
def get_courses(
    keyword: Optional[str] = None,
    min_fee: Optional[int] = None,
    max_fee: Optional[int] = None
):
    result = courses

    if keyword:
        keyword = keyword.lower()
        result = [
            c for c in result
            if keyword in c["name"].lower()
            or keyword in c["code"].lower()
        ]

    if min_fee is not None:
        result = [c for c in result if c["fee"] >= min_fee]

    if max_fee is not None:
        result = [c for c in result if c["fee"] <= max_fee]

    return result

@app.get("/courses/{course_id}")
def get_course(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return course

    raise HTTPException(status_code=404, detail="Course not found")

@app.post("/courses")
def create_course(course: Course):

    # Kiểm tra code trùng
    for c in courses:
        if c["code"] == course.code:
            raise HTTPException(
                status_code=400,
                detail="Course code already exists"
            )

    new_course = {
        "id": max([c["id"] for c in courses]) + 1 if courses else 1,
        **course.model_dump()
    }

    courses.append(new_course)
    return {
        "message": "Course created successfully",
        "course": new_course
    }

@app.put("/courses/{course_id}")
def update_course(course_id: int, updated_course: Course):

    for index, course in enumerate(courses):

        if course["id"] == course_id:

            # Không cho trùng code với khóa học khác
            for c in courses:
                if c["code"] == updated_course.code and c["id"] != course_id:
                    raise HTTPException(
                        status_code=400,
                        detail="Course code already exists"
                    )

            courses[index] = {
                "id": course_id,
                **updated_course.model_dump()
            }

            return {
                "message": "Course updated successfully",
                "course": courses[index]
            }

    raise HTTPException(status_code=404, detail="Course not found")

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):

    for index, course in enumerate(courses):
        if course["id"] == course_id:
            deleted = courses.pop(index)
            return {
                "message": "Course deleted successfully",
                "course": deleted
            }

    raise HTTPException(status_code=404, detail="Course not found")