from pydantic import BaseModel, EmailStr
from typing import Optional, List

# ==========================================
# 1. DATA COMING IN (Request Payloads)
# ==========================================

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: str = "STUDENT"
    subdomain: Optional[str] = None
    logo_url: Optional[str] = None
    webname: Optional[str] = None

class UserUpdate(BaseModel):
    payout_method: Optional[str] = None
    payout_details: Optional[str] = None
    logo_url: Optional[str] = None
    webname: Optional[str] = None


# ==========================================
# 2. DATA GOING OUT (Response Payloads)
# ==========================================

# Base Profile (Fields everyone has)
class UserProfileBase(BaseModel):
    id: int
    email: EmailStr
    role: str

    class Config:
        from_attributes = True # Allows Pydantic to read SQLAlchemy models

# Student Profile
class StudentProfileResponse(UserProfileBase):
    # Students get to see their enrollments
    enrolled_courses: List[str] = [] 

# Instructor Profile
class InstructorProfileResponse(UserProfileBase):
    # Instructors get to see their SaaS business details
    subdomain: str
    payout_method: Optional[str] = None
    payout_details: Optional[str] = None 
    logo_url: Optional[str] = None
    webname: Optional[str] = None
    gross_revenue: float = 0.0 

# Admin Profile
class AdminProfileResponse(UserProfileBase):
    # Admins get to see system-level platform data
    total_platform_users: int = 0
    active_system_alerts: int = 0
    is_superadmin: bool = True

class StorefrontBrandingResponse(BaseModel):
    subdomain: str
    webname: Optional[str] = None
    logo_url: Optional[str] = None
    email: str

    class Config:
        from_attributes = True