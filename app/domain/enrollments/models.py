from sqlalchemy import Column, Integer, Boolean, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.domain.courses.models import Course

class Enrollment(Base):
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    enrolled_at = Column(DateTime(timezone=True), server_default=func.now())
    is_completed = Column(Boolean, default=False)

    # Relationships
    course = relationship("Course")
    lesson_progress = relationship("LessonProgress", back_populates="enrollment", cascade="all, delete-orphan")

    @property
    def course_title(self):
        return self.course.title if self.course else None

    @property
    def instructor_subdomain(self):
        return self.course.instructor_subdomain if self.course else None

class LessonProgress(Base):
    __tablename__ = "lesson_progress"

    id = Column(Integer, primary_key=True, index=True)
    enrollment_id = Column(Integer, ForeignKey("enrollments.id"), nullable=False)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    is_completed = Column(Boolean, default=False)
    
    # Automatically updates the timestamp whenever the student interacts with the lesson
    last_accessed = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    enrollment = relationship("Enrollment", back_populates="lesson_progress")