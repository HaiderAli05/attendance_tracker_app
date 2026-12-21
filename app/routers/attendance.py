from fastapi import APIRouter

router = APIRouter(prefix="/attendance", tags=["Attendance"])

@router.get("/attendance")
async def get_attendance():
    return {"attendance": ["Alice - Present", "Bob - Absent", "Charlie - Present"]}





