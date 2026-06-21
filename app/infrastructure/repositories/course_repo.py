from sqlalchemy.orm import Session
from app.domain.courses.models import Course,Module, Lesson
from app.domain.users.models import User
from app.domain.courses.schemas import CourseCreate,ModuleCreate, LessonCreate

class CourseRepository:
    def __init__(self, db: Session):
        self.db = db

    # ==========================================
    # 1. WRITE OPERATIONS
    # ==========================================
    def create_course(self, course_data: CourseCreate, instructor_id: int):
        db_course = Course(
            title=course_data.title,
            description=course_data.description,
            price=course_data.price,
            cover_image=course_data.cover_image,
            instructor_id=instructor_id,
            is_published=False # Always default to false until the instructor publishes it
        )
        self.db.add(db_course)
        self.db.commit()
        self.db.refresh(db_course)
        return db_course

    # ==========================================
    # 2. READ OPERATIONS (Multi-Tenancy)
    # ==========================================
    def get_courses_by_subdomain(self, subdomain: str):
        """
        THE MULTI-TENANT MAGIC:
        This replaces Django's get_queryset(). We join the Course table to the User table,
        and only return courses where the instructor's subdomain matches the requested URL.
        """
        return (
            self.db.query(Course)
            .join(User, Course.instructor_id == User.id)
            .filter(User.subdomain == subdomain)
            .filter(Course.is_published == True) # Students should only see published courses
            .all()
        )

    def get_course_by_id_and_subdomain(self, course_id: int, subdomain: str):
        """
        Ensures a student can't access a course ID that belongs to a different instructor's subdomain.
        """
        return (
            self.db.query(Course)
            .join(User, Course.instructor_id == User.id)
            .filter(Course.id == course_id)
            .filter(User.subdomain == subdomain)
            .first()
        )
    def get_courses_by_instructor_id(self, instructor_id: int):
        # Equivalent to: Course.objects.filter(instructor=user)
        return self.db.query(Course).filter(Course.instructor_id == instructor_id).all()

    def get_all_courses(self):
        # Equivalent to: Course.objects.all()
        return self.db.query(Course).all()
    
    def create_module(self, module_data: ModuleCreate, course_id: int):
        db_module = Module(
            course_id=course_id,
            title=module_data.title,
            description=module_data.description,
            order=module_data.order
        )
        self.db.add(db_module)
        self.db.commit()
        self.db.refresh(db_module)
        return db_module

    def create_lesson(self, lesson_data: LessonCreate, module_id: int):
        db_lesson = Lesson(
            module_id=module_id,
            title=lesson_data.title,
            description=lesson_data.description,
            video_url=lesson_data.video_url,
            file_size_mb=lesson_data.file_size_mb,
            order=lesson_data.order
        )
        self.db.add(db_lesson)
        self.db.commit()
        self.db.refresh(db_lesson)
        return db_lesson

    def get_module_by_id(self, module_id: int):
        return self.db.query(Module).filter(Module.id == module_id).first()
    
    