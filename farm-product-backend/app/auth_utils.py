import os
from datetime import datetime, timedelta, timezone
import bcrypt
import random
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Graceful import for JWT (supports both python-jose and PyJWT)
try:
    from jose import jwt, JWTError
except ImportError:
    import jwt as pyjwt
    class JWTError(Exception):
        pass
    class PyJWTAdapter:
        @staticmethod
        def encode(claims, key, algorithm="HS256"):
            return pyjwt.encode(claims, key, algorithm=algorithm)
        @staticmethod
        def decode(token, key, algorithms=["HS256"]):
            try:
                return pyjwt.decode(token, key, algorithms=algorithms)
            except Exception as e:
                raise JWTError(str(e))
    jwt = PyJWTAdapter()

SECRET_KEY = os.getenv("SECRET_KEY", "village_fresh_super_secure_jwt_secret_key_2026_antigravity")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

otp_store = {}

def hash_password(password: str) -> str:
    pwd_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(pwd_bytes, salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    pwd_bytes = plain_password.encode('utf-8')
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(pwd_bytes, hashed_bytes)

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": int(expire.timestamp())})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def generate_otp(mobile_number: str) -> str:
    otp = str(random.randint(100000, 999999))
    otp_store[mobile_number] = {
        "otp": otp,
        "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5)
    }
    return otp

def verify_otp(mobile_number: str, otp: str) -> bool:
    record = otp_store.get(mobile_number)
    if not record:
        return False
    if datetime.now(timezone.utc) > record["expires_at"]:
        del otp_store[mobile_number]
        return False
    if record["otp"] != otp:
        return False
    del otp_store[mobile_number]
    return True
