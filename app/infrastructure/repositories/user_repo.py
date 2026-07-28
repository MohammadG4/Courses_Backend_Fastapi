from sqlalchemy.orm import Session
from app.domain.users.models import User
from app.domain.users.schemas import UserCreate

class UserRepository:
    # We inject the database session here so the repo can talk to PostgreSQL
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_email(self, email: str):
        # The ONLY place in your app where a SQL query happens for this action
        return self.db.query(User).filter(User.email == email).first()

    def create_user(self, user_data: UserCreate, hashed_password: str):
        # Create the SQLAlchemy model object
        db_user = User(
            email=user_data.email,
            hashed_password=hashed_password,
            role=user_data.role,
            subdomain=user_data.subdomain,
            logo_url=user_data.logo_url,
            webname=user_data.webname
        )
        # Save it to the database
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user
    def get_user_by_id(self, user_id: int):
        # The ONLY place we write the SQL query to fetch a user by ID
        return self.db.query(User).filter(User.id == user_id).first()
    def get_user_by_subdomain(self, subdomain: str):
        return self.db.query(User).filter(User.subdomain == subdomain).first()
    def update_user(self, user: User):
        # We just commit the changes to the existing SQLAlchemy user object
        self.db.commit()
        self.db.refresh(user)
        return user