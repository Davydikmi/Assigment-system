from .auth import router as auth_router, auth_api_router
from .submissions import router as submissions_router
from .dashboard import router as dashboard_router
from .teacher import router as teacher_router
from .student import router as student_router
from .blockchain import router as blockchain_router

__all__ = ["auth_router", "auth_api_router", "submissions_router", "dashboard_router", "teacher_router", "student_router", "blockchain_router"]
