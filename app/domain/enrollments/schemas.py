from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

# ==========================================
# 1. DATA COMING IN (Requests)
# ==========================================

class EnrollmentCreate(BaseModel):
    course_id: int

class LessonProgressUpdate(BaseModel):
    is_completed: bool


# ==========================================
# 2. DATA GOING OUT (Responses)
# ==========================================

class LessonProgressResponse(BaseModel):
    id: int
    lesson_id: int
    is_completed: bool
    last_accessed: datetime

    class Config:
        from_attributes = True

class EnrollmentResponse(BaseModel):
    id: int
    student_id: int
    course_id: int
    enrolled_at: datetime
    is_completed: bool
    course_title: Optional[str] = None
    instructor_subdomain: Optional[str] = None
    
    # Automatically nest the student's lesson progress inside their enrollment data
    lesson_progress: List[LessonProgressResponse] = []

    class Config:
        from_attributes = True