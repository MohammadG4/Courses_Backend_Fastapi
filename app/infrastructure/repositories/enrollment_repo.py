from sqlalchemy.orm import Session
from app.domain.enrollments.models import Enrollment, LessonProgress
from app.domain.courses.models import Course

class EnrollmentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_enrollment(self, student_id: int, course_id: int):
        return self.db.query(Enrollment).filter(
            Enrollment.student_id == student_id,
            Enrollment.course_id == course_id
        ).first()

    def create_enrollment(self, student_id: int, course_id: int):
        db_enrollment = Enrollment(student_id=student_id, course_id=course_id)
        self.db.add(db_enrollment)
        self.db.commit()
        self.db.refresh(db_enrollment)
        return db_enrollment

    def get_student_dashboard(self, student_id: int):
        # Fetch all enrollments for this student
        return self.db.query(Enrollment).filter(Enrollment.student_id == student_id).all()

    def upsert_lesson_progress(self, enrollment_id: int, lesson_id: int, is_completed: bool):
        # Check if the progress tracker already exists
        progress = self.db.query(LessonProgress).filter(
            LessonProgress.enrollment_id == enrollment_id,
            LessonProgress.lesson_id == lesson_id
        ).first()

        if progress:
            # Update existing
            progress.is_completed = is_completed
        else:
            # Create new
            progress = LessonProgress(
                enrollment_id=enrollment_id, 
                lesson_id=lesson_id, 
                is_completed=is_completed
            )
            self.db.add(progress)
            
        self.db.commit()
        self.db.refresh(progress)
        return progress