from jose import jwt, JWTError
from fastapi import HTTPException

SECRET = "super-secret-key-change-this"
ALGO = "HS256"

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGO])
        return payload
    except JWTError:
        raise HTTPException(401, "Invalid token")


def get_tenant_from_token(token: str):
    payload = verify_token(token)

    tenant = payload.get("tenant")
    if not tenant:
        raise HTTPException(401, "Tenant missing in token")

    return tenant