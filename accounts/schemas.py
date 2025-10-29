from pydantic import BaseModel,field_validator,model_validator,EmailStr
from .models import ChoosetransactionCHOSEenum
from sqlalchemy import (Column, Integer, String, Date, ForeignKey, Table, Float,DateTime,DECIMAL)
from decimal import Decimal 

class LoginSchema(BaseModel):
    username:str
    password:str


class TransactionSchema(BaseModel):
    transaction_type: ChoosetransactionCHOSEenum
    amount: Decimal
    description: str

class BalanceSchema(BaseModel):
    balance: Decimal

class UserSchema(BaseModel):
    username:str
    email:EmailStr
    
    role:str
    password:str
    confirm:str

    
    @model_validator(mode="before")
    def password(value):
        if value['password'] != value['confirm']:
            raise ValueError('Passwords do not match')
        return value
    


class LoginSchema(BaseModel):
    username:str
    password:str


class RoleSchema(BaseModel):
    name:str
    description:str

class AddPermissionSchema(BaseModel):
    user_id:int
    perm_id: list[int]

class AddRolePermissionSchema(BaseModel):
    role_id: int
    perm_id: list[int]