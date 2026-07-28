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

from fastapi import HTTPException
from app.infrastructure.repositories.user_repo import UserRepository
from app.domain.users.schemas import AdminProfileResponse, UserCreate,  StudentProfileResponse, InstructorProfileResponse, UserUpdate
from passlib.context import CryptContext

# Set up the password hashing configuration
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserService:
    # We inject the Repository into the Service
    def __init__(self, repository: UserRepository):
        self.repository = repository

    def register_new_user(self, user_data: UserCreate):
        # RULE 1: Check if the email is already in use
        existing_user = self.repository.get_user_by_email(user_data.email)
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")

        # RULE 2: Never save plain text passwords. Hash it securely.
        hashed_pw = pwd_context.hash(user_data.password)

        # RULE 3: Everything is valid. Tell the repository to save the user.
        return self.repository.create_user(user_data, hashed_pw)
    

    def get_user_profile(self, user_id: int):
        # 1. Ask the repository to get the raw database user
        user = self.repository.get_user_by_id(user_id)
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # 2. Check the role and format the data using the correct Schema
        if user.role == "INSTRUCTOR":
            # Formats as Instructor (includes subdomain, revenue, etc.)
            return InstructorProfileResponse.model_validate(user)
        elif user.role == "ADMIN":  # <--- THE BRAND NEW LOGIC
            return AdminProfileResponse.model_validate(user)
        else:
            # Formats as Student (includes enrolled courses, etc.)
            return StudentProfileResponse.model_validate(user)
    def update_user_profile(self, user_id: int, update_data: UserUpdate):
        user = self.repository.get_user_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Update the fields if they were provided in the request
        if update_data.payout_method is not None:
            user.payout_method = update_data.payout_method
        if update_data.payout_details is not None:
            user.payout_details = update_data.payout_details
        if update_data.logo_url is not None:
            user.logo_url = update_data.logo_url
        if update_data.webname is not None:
            user.webname = update_data.webname

        # Save and return the updated user using the logic we already wrote!
        updated_user = self.repository.update_user(user)
        return self.get_user_profile(user_id) # Re-use the formatting logic

    def get_storefront_branding(self, subdomain: str):
        user = self.repository.get_user_by_subdomain(subdomain)
        if not user or user.role != "INSTRUCTOR":
            raise HTTPException(status_code=404, detail="Instructor website not found")
        return user