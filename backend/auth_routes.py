
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from backend.database import get_connection
from backend.auth import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token
)
from backend.schemas import (
    SignupRequest,
    LoginRequest,
    AuthResponse,
    UserResponse
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    payload = verify_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user_id = payload.get("sub")

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    conn = get_connection()

    try:
        user = conn.execute(
            "SELECT id, name, email, role FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if user is None:
            raise HTTPException(
                status_code=401,
                detail="User not found"
            )

        return dict(user)

    finally:
        conn.close()


# Admin permission check
def get_admin_user(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return current_user


@router.post("/signup", response_model=AuthResponse)
def signup(user: SignupRequest):
    conn = get_connection()

    try:
        existing_user = conn.execute(
            "SELECT id FROM users WHERE email = ?",
            (user.email,)
        ).fetchone()

        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )

        hashed_password = hash_password(user.password)

        cursor = conn.execute(
            """
            INSERT INTO users (name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
            """,
            (user.name, user.email, hashed_password, "fan")
        )

        conn.commit()

        user_id = cursor.lastrowid

        access_token = create_access_token({
            "sub": str(user_id),
            "role": "fan"
        })

        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(
                id=user_id,
                name=user.name,
                email=user.email,
                role="fan"
            )
        )

    finally:
        conn.close()


@router.post("/login", response_model=AuthResponse)
def login(user: LoginRequest):
    conn = get_connection()

    try:
        existing_user = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (user.email,)
        ).fetchone()

        if not existing_user or not verify_password(
            user.password,
            existing_user["password_hash"]
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        access_token = create_access_token({
            "sub": str(existing_user["id"]),
            "role": existing_user["role"]
        })

        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(
                id=existing_user["id"],
                name=existing_user["name"],
                email=existing_user["email"],
                role=existing_user["role"]
            )
        )

    finally:
        conn.close()


@router.get("/me")
def get_my_profile(
    current_user: dict = Depends(get_current_user)
):
    return {
        "user": current_user
    }
@router.get("/admin-check")
def admin_check(current_user: dict = Depends(get_admin_user)):
    return {"message": "Admin access granted"}