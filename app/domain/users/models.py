from sqlalchemy import Column, Integer, String
from app.core.database import Base # We will create this standard setup later

class User(Base):
    __tablename__ = "users"

    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Core Auth
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    
    # SaaS Fields
    role = Column(String, default="STUDENT") # INSTRUCTOR, STUDENT, ADMIN
    subdomain = Column(String, unique=True, index=True, nullable=True) # Tenant identifier
    payout_method = Column(String, nullable=True) # PAYPAL, INSTAPAY, etc.
    payout_details = Column(String, nullable=True) # <-- NEW: Add this line
    logo_url = Column(String, nullable=True) # Custom storefront logo image
    webname = Column(String, nullable=True) # Custom storefront dynamic website title