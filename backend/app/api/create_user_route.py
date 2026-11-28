from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.models import User
from app.core.schemas import UserCreate, UserVerify
from app.core.utils import hash_password, verify_password, create_access_token

router = APIRouter()

@router.post("/create-user", response_model=dict)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # Check if email or username already exists
    existing_user = db.query(User).filter((User.email == user.email) | (User.username == user.username)).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User with this email or username already exists")

    # Hash the password before storing it
    hashed_pwd = hash_password(user.password)

    new_user = User(
        username=user.username,
        role=user.role,
        email=user.email,
        password=hashed_pwd  
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {"message": "User created successfully", "user_id": new_user.id}



@router.post("/verify-user", response_model=dict)
def verify_user(user: UserVerify, db: Session = Depends(get_db)):
    user_details = db.query(User).filter(User.username == user.username).first()

    if not user_details or not verify_password(user.password, user_details.password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token(user_details.id, user_details.role)
    return {
        "message": "Login successful",
        "token": token,
        "user_id": user_details.id,
        "role": user_details.role,
    }
