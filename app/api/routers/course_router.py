from typing import List
from fastapi import APIRouter, Depends, status
from app.domain.courses.schemas import CourseCreate, CourseResponse, LessonCreate, LessonResponse, ModuleCreate, ModuleResponse
from app.domain.users.models import User
from app.services.course_service import CourseService
from app.api.dependencies import get_course_service, get_current_instructor

router = APIRouter(
    prefix="/api/courses",
    tags=["Courses"]
)

# 1. Instructor creating a new course
@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
def create_course(
    course_data: CourseCreate,
    # In reality, user_id and role come from the JWT Token. We'll simulate it for now.
    user_id: int = 1, 
    user_role: str = "INSTRUCTOR",
    service: CourseService = Depends(get_course_service)
):
    return service.create_new_course(course_data, user_id, user_role)

# 2. Student loading an instructor's website (The Multi-Tenant Endpoint)
@router.get("/{subdomain}", response_model=List[CourseResponse])
def get_courses_for_subdomain(
    subdomain: str, # FastAPI automatically extracts this from the URL!
    service: CourseService = Depends(get_course_service)
):
    
    return service.get_tenant_courses(subdomain)

@router.post("/{course_id}/modules", response_model=ModuleResponse, status_code=status.HTTP_201_CREATED)
def create_module_for_course(
    course_id: int,
    module_data: ModuleCreate,
    service: CourseService = Depends(get_course_service),
    # THE FIX: We dynamically inject the currently logged-in user!
    current_user: User = Depends(get_current_instructor) 
):
    # Now we dynamically pass the real user's ID and Subdomain to the service
    return service.add_module_to_course(
        course_id=course_id, 
        module_data=module_data, 
        subdomain=current_user.subdomain, # Extracted securely from the database/token
        user_id=current_user.id           # Extracted securely from the database/token
    )
# 2. Add a Lesson to a Module
@router.post("/modules/{module_id}/lessons", response_model=LessonResponse, status_code=status.HTTP_201_CREATED)
def create_lesson_for_module(
    module_id: int,
    lesson_data: LessonCreate,
    service: CourseService = Depends(get_course_service),
    # THE FIX: We dynamically inject the currently logged-in user!
    current_user: User = Depends(get_current_instructor) 
):
    # Now we dynamically pass the real user's ID and Subdomain to the service
    return service.add_lesson_to_module(
        module_id=module_id, 
        lesson_data=lesson_data, 
        subdomain=current_user.subdomain, # Extracted securely from the database/token
        user_id=current_user.id           # Extracted securely from the database/token
    )