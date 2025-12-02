from fastapi import APIRouter, HTTPException
from app.modules.auth import service, schemas

router = APIRouter(prefix="/auth", tags=["authentication"])
auth_service = service.AuthService()

@router.post("/register", response_model=schemas.TokenResponse)
async def register(user_data: schemas.UserRegister):
    try:
        tokens = await auth_service.register_user(user_data)
        return tokens
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login", response_model=schemas.TokenResponse)
async def login(credentials: schemas.UserLogin):
    try:
        tokens = await auth_service.login_user(credentials)
        return tokens
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid credentials")

# We'll implement these later
@router.post("/logout")
async def logout():
    pass

@router.post("/refresh")
async def refresh_token():
    pass

@router.get("/me")
async def get_current_user():
    pass