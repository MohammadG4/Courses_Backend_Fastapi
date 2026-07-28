from fastapi import HTTPException
from app.infrastructure.repositories.course_repo import CourseRepository
from app.domain.courses.schemas import CourseCreate, LessonCreate,ModuleCreate

class CourseService:
    def __init__(self, repository: CourseRepository):
        self.repository = repository

    def create_new_course(self, course_data: CourseCreate, user_id: int, user_role: str):
        # BUSINESS RULE 1: Only Instructors can create courses
        if user_role != "INSTRUCTOR":
            raise HTTPException(status_code=403, detail="Only instructors can create courses.")
        
        return self.repository.create_course(course_data, instructor_id=user_id)

    def get_tenant_courses(self, subdomain: str):
        # BUSINESS RULE 2: Fetch public courses for a specific instructor's website
        courses = self.repository.get_courses_by_subdomain(subdomain)
        if not courses:
            raise HTTPException(status_code=404, detail="No courses found for this instructor.")
        return courses

    def verify_course_ownership(self, course_id: int, subdomain: str, user_id: int):
        # BUSINESS RULE 3: Security check before adding Modules or Lessons
        course = self.repository.get_course_by_id_and_subdomain(course_id, subdomain)
        if not course:
            raise HTTPException(status_code=404, detail="Course not found")
        if course.instructor_id != user_id:
            raise HTTPException(status_code=403, detail="You do not own this course.")
        return course
    def get_dashboard_courses(self, user_id: int, user_role: str):
        # Replicates Django's Admin and Instructor get_queryset rules
        if user_role == "ADMIN":
            return self.repository.get_all_courses()
        elif user_role == "INSTRUCTOR":
            return self.repository.get_courses_by_instructor_id(user_id)
        else:
            raise HTTPException(status_code=403, detail="Students do not have a dashboard.")
        

    def add_module_to_course(self, course_id: int, module_data: ModuleCreate, subdomain: str, user_id: int):
        # SECURITY CHECK: Does this user actually own this course?
        self.verify_course_ownership(course_id, subdomain, user_id)
        
        # If the check passes, create the module
        return self.repository.create_module(module_data, course_id)

    def add_lesson_to_module(self, module_id: int, lesson_data: LessonCreate, subdomain: str, user_id: int):
        # 1. Fetch the module to find out which course it belongs to
        module = self.repository.get_module_by_id(module_id)
        if not module:
            raise HTTPException(status_code=404, detail="Module not found")

        # 2. SECURITY CHECK: Does the user own the parent course?
        self.verify_course_ownership(module.course_id, subdomain, user_id)

        # 3. If safe, create the lesson
        return self.repository.create_lesson(lesson_data, module_id)

    def publish_course(self, course_id: int, subdomain: str, user_id: int):
        self.verify_course_ownership(course_id, subdomain, user_id)
        return self.repository.publish_course(course_id)

    def update_course(self, course_id: int, course_data: CourseCreate, subdomain: str, user_id: int):
        self.verify_course_ownership(course_id, subdomain, user_id)
        return self.repository.update_course(course_id, course_data)

    def delete_course(self, course_id: int, subdomain: str, user_id: int):
        self.verify_course_ownership(course_id, subdomain, user_id)
        return self.repository.delete_course(course_id)

    def update_module(self, module_id: int, module_data: ModuleCreate, subdomain: str, user_id: int):
        module = self.repository.get_module_by_id(module_id)
        if not module:
            raise HTTPException(status_code=404, detail="Module not found")
        self.verify_course_ownership(module.course_id, subdomain, user_id)
        return self.repository.update_module(module_id, module_data)

    def delete_module(self, module_id: int, subdomain: str, user_id: int):
        module = self.repository.get_module_by_id(module_id)
        if not module:
            raise HTTPException(status_code=404, detail="Module not found")
        self.verify_course_ownership(module.course_id, subdomain, user_id)
        return self.repository.delete_module(module_id)

    def update_lesson(self, lesson_id: int, lesson_data: LessonCreate, subdomain: str, user_id: int):
        lesson = self.repository.get_lesson_by_id(lesson_id)
        if not lesson:
            raise HTTPException(status_code=404, detail="Lesson not found")
        module = self.repository.get_module_by_id(lesson.module_id)
        if not module:
            raise HTTPException(status_code=404, detail="Parent module not found")
        self.verify_course_ownership(module.course_id, subdomain, user_id)
        return self.repository.update_lesson(lesson_id, lesson_data)

    def delete_lesson(self, lesson_id: int, subdomain: str, user_id: int):
        lesson = self.repository.get_lesson_by_id(lesson_id)
        if not lesson:
            raise HTTPException(status_code=404, detail="Lesson not found")
        module = self.repository.get_module_by_id(lesson.module_id)
        if not module:
            raise HTTPException(status_code=404, detail="Parent module not found")
        self.verify_course_ownership(module.course_id, subdomain, user_id)
        return self.repository.delete_lesson(lesson_id)

    def toggle_publish_course(self, course_id: int, subdomain: str, user_id: int):
        self.verify_course_ownership(course_id, subdomain, user_id)
        return self.repository.toggle_publish_course(course_id)

    def get_course_details(self, course_id: int):
        course = self.repository.get_course_by_id(course_id)
        if not course:
            raise HTTPException(status_code=404, detail="Course not found")

        # Proactively check and generate 'Course Overview' module for existing courses
        has_overview = any(m.title == "Course Overview" for m in course.modules)
        if not has_overview:
            from app.domain.courses.models import Module
            db_module = Module(
                course_id=course.id,
                title="Course Overview",
                description=course.description or "Welcome to the course! Here is a summary of what you will learn.",
                order=1
            )
            self.repository.db.add(db_module)
            self.repository.db.commit()
            self.repository.db.refresh(course)

        return course