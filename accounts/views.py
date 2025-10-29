import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Response,Request
from .schemas import *
from sqlalchemy.orm import Session
from db_config import get_my_db
from .helpers import *
from .models import *
from .permission import *

account_app = APIRouter()



@account_app.post("/register")
async def register_view(user_data:UserSchema,db:Session = Depends(get_my_db)):
    hashed_password = hash_password(user_data.password)
    user =  UserModel(username = user_data.username,email=user_data.email,password=hashed_password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return f'User created succesfully'



@account_app.post("/login")
async def login_view(user_data: LoginSchema, response: Response, db: Session = Depends(get_my_db)):
    user = authenticate(user_data.username, user_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Username or password is incorrect")

    existing_session = db.query(SessionModel).filter(SessionModel.user_id == user.id).first()
    if existing_session:
        db.delete(existing_session)
        db.commit()
        response.delete_cookie("session_key")

    # Сессияи нав месозем
    token = str(uuid.uuid4())
    new_session = SessionModel(token=token, user_id=user.id)
    db.add(new_session)
    db.commit()
    response.set_cookie(key="session_key", value=token, httponly=True)

    return {"message": "Logged in successfully"}


@account_app.post("/logout",dependencies=[Depends(is_authenticated)])
async def logout_view(response:Response,request:Request,db:Session = Depends(get_my_db)):
    session_key = request.cookies.get("session_key")
    session = db.query(SessionModel).filter(SessionModel.token == session_key).first()
    
    if session:
        db.delete(session)
        db.commit()
        response.delete_cookie("session_key")
        return {"message": "User logged out"}
    return {"message":"Not logged in user"}


@account_app.post("/add-role", dependencies=[Depends(is_authenticated)])
async def add_role_view(role_data: RoleSchema, db: Session = Depends(get_my_db)):
    new_role = RoleModel(**role_data.dict())
    db.add(new_role)
    db.commit()
    db.refresh(new_role)
    return {"message": "Role added successfully"}

@account_app.post("/add-user-to-role/{user_id}/{role_id}", dependencies=[Depends(is_authenticated)])
async def add_user_to_role_view(user_id: int, role_id: int, db: Session = Depends(get_my_db)):
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    role = db.query(RoleModel).filter(RoleModel.id == role_id).first()

    if not user or not role:
        raise HTTPException(status_code=404, detail="User or Role not found")

    user.roles.append(role)
    db.commit()
    return {"message": "Role assigned to user successfully"}

@account_app.post("/add-permission-to-role/{role_id}/{perm_id}", dependencies=[Depends(is_authenticated)])
async def add_permission_to_role_view(data:AddRolePermissionSchema, db: Session = Depends(get_my_db)):
    role = db.query(RoleModel).filter(RoleModel.id == data.role_id).first()
    permission = db.query(PermissionModel).filter(PermissionModel.id.in_(data.perm_id)).all()

    if not role or not permission:
        raise HTTPException(status_code=404, detail="Role or Permission not found")
    for per in permission:
        if per not in role.permissions:
            role.permissions.append(per)
    db.add(role)
    db.commit()
    db.refresh(role)
    return {"message": "Permission assigned to role successfully"}

@account_app.post("/add-user-permission/{user_id}/{perm_id}", dependencies=[Depends(is_authenticated)])
async def add_user_permission_view(data: AddPermissionSchema, db: Session = Depends(get_my_db), _:None = Depends(has_permission('add_permissions'))):
    user = db.query(UserModel).filter(UserModel.id == data.user_id).first()
    permissions = db.query(PermissionModel).filter(PermissionModel.id.in_(data.perm_id)).all()

    if not user or not permissions:
        raise HTTPException(status_code=404, detail="User or Permission not found")
    for per in permissions:
        if per not in user.permissions:
            user.permissions.append(per)
    db.add(user)
    db.commit()
    db.refresh(user)
    print(permissions)
    return {"message": "Permission assigned to user successfully"}

@account_app.get('/test', dependencies=[Depends(is_authenticated),])
async def test_view(_:None = Depends(has_permission("add_users"))):
    return {'message': "private view"}



@account_app.get("/balance", dependencies=[Depends(is_authenticated)])
async def get_balance_view(request: Request, db: Session = Depends(get_my_db)):

    user = is_authenticated(request)
    balance = db.query(BalanceModel).filter(BalanceModel.user_id == user.id).first()

    if not balance:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="this account not exists.")

    return {"balance": balance.balance}



@account_app.post("/transaction", dependencies=[Depends(is_authenticated)])
async def create_transaction_view(
    transaction_data: TransactionSchema, 
    request: Request, 
    db: Session = Depends(get_my_db)
):
    user = is_authenticated(request)
    balance = db.query(BalanceModel).filter(BalanceModel.user_id == user.id).first()


    if not balance:
        balance = BalanceModel(user_id=user.id, balance=0)
        db.add(balance)
        db.commit()
        db.refresh(balance)


    if transaction_data.transaction_type == ChoosetransactionCHOSEenum.coming:
        balance.balance += transaction_data.amount
    elif transaction_data.transaction_type == ChoosetransactionCHOSEenum.consumption:
        if balance.balance < transaction_data.amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="you don't have enough money"
            )
        balance.balance -= transaction_data.amount

    new_transaction = TransactionModel(transaction_type=transaction_data.transaction_type,amount=transaction_data.amount,description=transaction_data.description,user_id=user.id)

    db.add(new_transaction)
    db.commit()
    db.refresh(balance)

    return {
        "message": "The operation successfully completed",
        "new_balance": balance.balance
    }




@account_app.get("/transactions", dependencies=[Depends(is_authenticated)])
async def get_transactions_view(request: Request, db: Session = Depends(get_my_db)):

    user = is_authenticated(request)
    transactions = db.query(TransactionModel).filter(TransactionModel.user_id == user.id).all()

    return transactions