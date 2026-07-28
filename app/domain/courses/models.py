from sqlalchemy import Column, DateTime, Integer, String, Boolean, Float, ForeignKey, Text, func
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.domain.users.models import User

class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False) # [cite: 1041]
    description = Column(Text, nullable=True) # [cite: 1042]
    instructor_id = Column(Integer, ForeignKey("users.id"), nullable=False) # [cite: 1043]
    price = Column(Float, default=0.0) # [cite: 1044]
    is_published = Column(Boolean, default=False) # [cite: 1045]
    cover_image = Column(String, nullable=True) # [cite: 1046]
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # Relationships
    instructor = relationship("User")
    modules = relationship("Module", back_populates="course", cascade="all, delete-orphan")

    @property
    def instructor_subdomain(self):
        return self.instructor.subdomain if self.instructor else None

class Module(Base):
    __tablename__ = "modules"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False) # [cite: 1048]
    title = Column(String, nullable=False) # [cite: 1049]
    description = Column(Text, nullable=True) # [cite: 652]
    order = Column(Integer, default=0) # [cite: 1050]

    # Relationships
    course = relationship("Course", back_populates="modules")
    lessons = relationship("Lesson", back_populates="module", cascade="all, delete-orphan")

class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey("modules.id"), nullable=False) # [cite: 1052]
    title = Column(String, nullable=False) # [cite: 1053]
    description = Column(Text, nullable=True) # [cite: 652]
    video_url = Column(String, nullable=True) # [cite: 1054]
    file_size_mb = Column(Float, default=0.0) # [cite: 1055]
    order = Column(Integer, default=0) # [cite: 1056]

    # Relationships
    module = relationship("Module", back_populates="lessons")