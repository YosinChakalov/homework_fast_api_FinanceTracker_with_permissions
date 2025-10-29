import getpass
from db_config import get_my_db
from accounts.models import UserModel
from accounts.helpers import hash_password

def create_superuser():
    username = input('username: ')
    email = input("email: ")
    password = getpass.getpass("password: ")
    password_confirm = getpass.getpass("Confirm password: ")

    if not email or email=='':
        email = 'emailAdministraitor@gmail.com'
    if username and password == password_confirm:
        session = get_my_db()
        db = next(session)
        user_exists = db.query(UserModel).filter(UserModel.username == username).first()
        if user_exists:
            return "user already exists"
        pas_hash = hash_password(password)
        user = UserModel(username = username,password = pas_hash, email = email, is_superuser = True)
        db.add(user)
        db.commit()
        db.refresh(user)
        return "Super user created"