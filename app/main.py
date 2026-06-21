from fastapi import FastAPI
from app.api.routers import user_router,course_router
from app.core.database import Base, engine

# Create the database tables (In production, use Alembic for migrations instead)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Course SaaS Platform")

# Register our user routes
app.include_router(user_router.router)
app.include_router(course_router.router)

@app.get("/")
def health_check():
    return {"status": "System is operational"}