from dataclasses import dataclass
from functools import lru_cache
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from .config import get_settings

bearer = HTTPBearer(auto_error=False)

@dataclass
class CurrentUser:
    id: str
    email: str | None

@lru_cache
def jwks() -> jwt.PyJWKClient:
    # Supabase publishes the public keys it signs login tokens with
    return jwt.PyJWKClient(f"{get_settings().supabase_url}/auth/v1/.well-known/jwks.json")

def get_current_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> CurrentUser:
    if creds is None:
        raise HTTPException(401, "Missing bearer token")
    try:
        key = jwks().get_signing_key_from_jwt(creds.credentials)
        claims = jwt.decode(
            creds.credentials, key.key,
            algorithms=["ES256", "RS256"],
            audience="authenticated",
            issuer=f"{get_settings().supabase_url}/auth/v1",
        )
    except jwt.PyJWTError as e:
        raise HTTPException(401, f"Invalid token: {e}")
    return CurrentUser(id=claims["sub"], email=claims.get("email"))