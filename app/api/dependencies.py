from fastapi import Depends
from sqlalchemy.orm import Session
from app.core.database import SessionLocal # Standard SQLAlchemy setup
from app.infrastructure.repositories.course_repo import CourseRepository
from app.infrastructure.repositories.user_repo import UserRepository
from app.services.course_service import CourseService
from app.services.user_service import UserService
from app.infrastructure.repositories.enrollment_repo import EnrollmentRepository
from app.services.enrollment_service import EnrollmentService
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import jwt
from app.core.security import SECRET_KEY, ALGORITHM
# Assuming you already have get_db and UserRepository in this file

# This tells FastAPI where the frontend sends its email/password to get a token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/users/login")
# 1. Yield a database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 2. Inject the DB into the Repository
def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    return UserRepository(db)

# 3. Inject the Repository into the Service
def get_user_service(repository: UserRepository = Depends(get_user_repository)) -> UserService:
    return UserService(repository)

def get_course_repository(db: Session = Depends(get_db)) -> CourseRepository:
    return CourseRepository(db)

def get_course_service(repository: CourseRepository = Depends(get_course_repository)) -> CourseService:
    return CourseService(repository)


def get_enrollment_repository(db: Session = Depends(get_db)) -> EnrollmentRepository:
    return EnrollmentRepository(db)

def get_enrollment_service(repository: EnrollmentRepository = Depends(get_enrollment_repository)) -> EnrollmentService:
    return EnrollmentService(repository)



def get_current_user(
    token: str = Depends(oauth2_scheme), 
    db: Session = Depends(get_db)
):
    """The Bouncer at the front door. Checks if the token is valid."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # 1. Decode the JWT token securely
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # We will use the 'sub' (subject) field of the token to store the user_id
        user_id: int = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except jwt.PyJWTError: 
        # Token is expired, fake, or corrupted
        raise credentials_exception

    # 2. Fetch the actual user from the database
    repo = UserRepository(db)
    user = repo.get_user_by_id(user_id)
    if user is None:
        raise credentials_exception

    return user

def get_current_instructor(current_user = Depends(get_current_user)):
    """The VIP Manager. Checks if the validated user is actually an INSTRUCTOR."""
    if current_user.role != "INSTRUCTOR":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must be an instructor to perform this action."
        )
    return current_user

def get_current_student(current_user = Depends(get_current_user)):
    """A helper guard for student-only endpoints."""
    if current_user.role != "STUDENT":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can access this."
        )
    return current_user