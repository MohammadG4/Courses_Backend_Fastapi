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

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routers import user_router, course_router, enrollment_router
from app.core.database import Base, engine

# Create the database tables (In production, use Alembic for migrations instead)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Course SaaS Platform")

# CORS middleware for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register our routes
app.include_router(user_router.router)
app.include_router(course_router.router)
app.include_router(enrollment_router.router)

@app.get("/")
def health_check():
    return {"status": "System is operational"}