import jwt
from datetime import datetime, timedelta

# In production, this MUST come from your .env file!
SECRET_KEY = "your-super-secret-key-keep-it-safe" 
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7 # Tokens last for 7 days

def create_access_token(data: dict):
    to_encode = data.copy()
    
    # Calculate the expiration time
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    
    # Generate the secure token string
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt