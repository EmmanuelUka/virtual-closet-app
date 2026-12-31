from fastapi import Depends, FastAPI
from .auth import CurrentUser, get_current_user

app = FastAPI(title="Virtual Closet API")

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/me")
def me(user: CurrentUser = Depends(get_current_user)):
    return {"id": user.id, "email": user.email}