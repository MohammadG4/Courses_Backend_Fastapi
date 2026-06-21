from typing import List
from fastapi import APIRouter, Depends, status
from app.domain.enrollments.schemas import EnrollmentCreate, EnrollmentResponse, LessonProgressUpdate, LessonProgressResponse
from app.services.enrollment_service import EnrollmentService
from app.api.dependencies import get_enrollment_service
# from app.core.security import get_current_user  <-- You will use this in production!

router = APIRouter(
    prefix="/api/enrollments",
    tags=["Enrollments"]
)

# 1. Student Dashboard (Get all courses they bought)
@router.get("/me", response_model=List[EnrollmentResponse])
def get_my_courses(
    # Mocking the JWT user for now
    user_id: int = 1,
    user_role: str = "STUDENT",
    service: EnrollmentService = Depends(get_enrollment_service)
):
    return service.get_my_enrollments(user_id, user_role)

# 2. Buy/Enroll in a Course
@router.post("/", response_model=EnrollmentResponse, status_code=status.HTTP_201_CREATED)
def enroll_in_course(
    enroll_data: EnrollmentCreate,
    user_id: int = 1,
    user_role: str = "STUDENT",
    service: EnrollmentService = Depends(get_enrollment_service)
):
    return service.enroll_student(user_id, enroll_data.course_id, user_role)

# 3. Mark a Lesson as Complete
@router.patch("/{course_id}/lessons/{lesson_id}/progress", response_model=LessonProgressResponse)
def mark_lesson_complete(
    course_id: int,
    lesson_id: int,
    progress_data: LessonProgressUpdate,
    user_id: int = 1,
    service: EnrollmentService = Depends(get_enrollment_service)
):
    return service.update_progress(user_id, course_id, lesson_id, progress_data.is_completed)