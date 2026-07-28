from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# ==========================================
# 1. DATA COMING IN (Requests)
# ==========================================

class CourseCreate(BaseModel):
    title: str
    description: Optional[str] = None
    price: float = 0.0
    cover_image: Optional[str] = None

class ModuleCreate(BaseModel):
    title: str
    description: Optional[str] = None
    order: int = 0

class LessonCreate(BaseModel):
    title: str
    description: Optional[str] = None
    video_url: Optional[str] = None
    file_size_mb: float = 0.0
    order: int = 0

# ==========================================
# 2. DATA GOING OUT (Responses)
# ==========================================

class LessonResponse(LessonCreate):
    id: int
    module_id: int

    class Config:
        from_attributes = True

class ModuleResponse(ModuleCreate):
    id: int
    course_id: int
    lessons: List[LessonResponse] = [] # Nests the lessons inside the module

    class Config:
        from_attributes = True

class CourseResponse(CourseCreate):
    id: int
    instructor_id: int
    is_published: bool
    modules: List[ModuleResponse] = [] # Nests the modules inside the course
    created_at: Optional[datetime] = None # datetime format
    instructor_subdomain: Optional[str] = None

    class Config:
        from_attributes = True