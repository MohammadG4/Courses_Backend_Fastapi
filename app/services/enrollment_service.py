from fastapi import HTTPException
from app.infrastructure.repositories.enrollment_repo import EnrollmentRepository
# We would also import the CourseRepo here to check if the course is published, 
# but for simplicity, we'll assume the frontend only shows published courses for now.

class EnrollmentService:
    def __init__(self, repository: EnrollmentRepository):
        self.repository = repository

    def enroll_student(self, student_id: int, course_id: int, user_role: str):
        if user_role != "STUDENT":
            raise HTTPException(status_code=403, detail="Only students can enroll in courses.")

        # BUSINESS RULE 1: Prevent duplicate enrollments
        existing = self.repository.get_enrollment(student_id, course_id)
        if existing:
            raise HTTPException(status_code=400, detail="You are already enrolled in this course.")

        return self.repository.create_enrollment(student_id, course_id)

    def get_my_enrollments(self, student_id: int, user_role: str):
        if user_role != "STUDENT":
            raise HTTPException(status_code=403, detail="Instructors do not have a student dashboard.")
        
        return self.repository.get_student_dashboard(student_id)

    def update_progress(self, student_id: int, course_id: int, lesson_id: int, is_completed: bool):
        # BUSINESS RULE 2: Security Check - Ensure they actually own this course before updating progress!
        enrollment = self.repository.get_enrollment(student_id, course_id)
        if not enrollment:
            raise HTTPException(status_code=403, detail="You must enroll before accessing this lesson.")

        return self.repository.upsert_lesson_progress(enrollment.id, lesson_id, is_completed)