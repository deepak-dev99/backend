from base import *
from passlib.context import CryptContext

# SECRET KEY (should be kept secret in .env or config)
SECRET_KEY = "your_super_secret_key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_SECONDS = 3600

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(raw_password: str) -> str:
    return pwd_context.hash(raw_password)


def verify_password(raw_password: str, stored_password: str) -> bool:
    # New (self-registered) accounts store a bcrypt hash. Existing accounts
    # created through the admin portal still store plain text, so fall back
    # to a direct compare for those instead of breaking their login.
    if stored_password and (stored_password.startswith("$2a$") or stored_password.startswith("$2b$") or stored_password.startswith("$2y$")):
        try:
            return pwd_context.verify(raw_password, stored_password)
        except Exception:
            return False

    return raw_password == stored_password

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()

    expire = datetime.utcnow() + (expires_delta or timedelta(seconds=ACCESS_TOKEN_EXPIRE_SECONDS))
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str, verify_sign: bool):
    
    
    decoded_jwt = None
    print("verify_signverify_sign",verify_sign,"verify_signverify_sign")
    if(verify_sign):
        decoded_jwt = jwt.decode(token, SECRET_KEY)
    else:
        decoded_jwt = jwt.decode(
            token,
            SECRET_KEY,
            options={
                "verify_signature": False,
                "verify_exp": False
            }
        )
        
        
    
    print(decoded_jwt.get("email"),"decoded_jwtdecoded_jwt")
    return decoded_jwt