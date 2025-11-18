from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext

SECRET_KEY = "financia-secret"
ALGORITHM = "HS256"

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")

def gerar_token(email):
    payload = {
        "sub": email,
        "exp": datetime.utcnow() + timedelta(hours=3)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verificar_senha(senha, hash_senha):
    return pwd.verify(senha, hash_senha)

def gerar_hash(senha):
    return pwd.hash(senha)
