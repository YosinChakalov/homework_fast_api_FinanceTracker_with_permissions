from fastapi import Depends, Request, HTTPException, status
from sqlalchemy.orm import Session
from db_config import get_my_db
from .models import SessionModel, UserModel

def is_authenticated(request: Request, db: Session = Depends(get_my_db)):
    credentials_error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not Authorized")
    session_key = request.cookies.get("session_key")

    if not session_key:
        raise credentials_error

    session = db.query(SessionModel).filter(SessionModel.token == session_key).first()

    if not session or not session.user:
        raise credentials_error

    return session.user

def has_permission(permission: str):
    def inner(current_user: UserModel = Depends(is_authenticated)):
        if current_user.is_superuser:
            return True
        for perm in current_user.permissions:
            if perm.name == permission:
                return True
        for role in current_user.roles:
            for perm in role.permissions:
                if perm.name == permission:
                    return True
        else:
            raise HTTPException(status_code=403, detail="You don't have access to this endpoint")
    return inner