from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/users")
async def get_users():
    return {"users": ["Alice", "Bob", "Charlie"]}
