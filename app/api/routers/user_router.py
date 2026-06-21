from fastapi import APIRouter, Depends, status
from typing import List, Union

from app.domain.courses.schemas import CourseResponse
from app.domain.users.schemas import AdminProfileResponse, UserCreate, StudentProfileResponse, InstructorProfileResponse, UserProfileBase, UserUpdate
from app.services.course_service import CourseService
from app.services.user_service import UserService
from app.api.dependencies import get_course_service, get_user_service

router = APIRouter(
    prefix="/api/users",
    tags=["Users"]
)

@router.post("/register", response_model=UserProfileBase, status_code=status.HTTP_201_CREATED)
def register_user(
    user_data: UserCreate, 
    # FastAPI automatically builds the service using the dependencies we defined!
    service: UserService = Depends(get_user_service) 
):
    # The router just calls the service and returns the result
    return service.register_new_user(user_data)

# Notice the response_model uses Union. This tells FastAPI's automated documentation 
# that this endpoint might return EITHER an Instructor profile OR a Student profile.
@router.get("/profile", response_model=Union[InstructorProfileResponse, StudentProfileResponse, AdminProfileResponse])
def get_profile(
    user_id: int, # In a real app, this ID would be extracted securely from the user's JWT token
    service: UserService = Depends(get_user_service)
):
    # The router just hands the ID to the service and returns whatever it gets back
    return service.get_user_profile(user_id)


@router.patch("/profile", response_model=Union[InstructorProfileResponse, StudentProfileResponse, AdminProfileResponse])
def update_profile(
    user_id: int, 
    update_data: UserUpdate,
    service: UserService = Depends(get_user_service)
):
    # The router just hands the data down to the service
    return service.update_user_profile(user_id, update_data)

@router.get("/dashboard/me", response_model=List[CourseResponse])
def get_instructor_dashboard(
    # In reality, user_id and role come from the JWT Token
    user_id: int = 1, 
    user_role: str = "INSTRUCTOR",
    service: CourseService = Depends(get_course_service)
):
    return service.get_dashboard_courses(user_id, user_role)