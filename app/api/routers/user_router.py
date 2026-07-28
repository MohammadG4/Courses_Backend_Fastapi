import bcrypt
# Fix for passlib compatibility with newer bcrypt versions
if not hasattr(bcrypt, "__about__"):
    bcrypt.__about__ = bcrypt

original_hashpw = bcrypt.hashpw
def patched_hashpw(password, salt):
    if isinstance(password, str):
        password_bytes = password.encode("utf-8")
    else:
        password_bytes = password
    
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
        
    if isinstance(password, str):
        return original_hashpw(password_bytes.decode("utf-8"), salt)
    return original_hashpw(password_bytes, salt)

bcrypt.hashpw = patched_hashpw

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import List, Union

from app.domain.courses.schemas import CourseResponse
from app.domain.users.schemas import AdminProfileResponse, UserCreate, StudentProfileResponse, InstructorProfileResponse, UserProfileBase, UserUpdate, StorefrontBrandingResponse
from app.services.course_service import CourseService
from app.services.user_service import UserService
from app.api.dependencies import get_course_service, get_user_service, get_user_repository
from app.infrastructure.repositories.user_repo import UserRepository
from app.core.security import create_access_token
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

router = APIRouter(
    prefix="/api/users",
    tags=["Users"]
)

@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    repo: UserRepository = Depends(get_user_repository)
):
    user = repo.get_user_by_email(form_data.username)
    if not user or not pwd_context.verify(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    access_token = create_access_token(data={"sub": str(user.id)})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "role": user.role,
        "email": user.email,
        "subdomain": user.subdomain,
        "logo_url": user.logo_url,
        "webname": user.webname
    }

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

@router.get("/storefront/{subdomain}", response_model=StorefrontBrandingResponse)
def get_storefront_branding(
    subdomain: str,
    service: UserService = Depends(get_user_service)
):
    return service.get_storefront_branding(subdomain)