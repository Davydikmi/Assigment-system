from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.config import config
from app.database import get_db
from app.services import AuthService
from app.repositories import UserRepository
from app.dependencies import get_current_user
from app.models import UserRole

router = APIRouter(tags=["auth"])
auth_api_router = APIRouter(prefix="/api/auth", tags=["auth"])

templates = Jinja2Templates(directory=config.TEMPLATES_FOLDER)


def _redirect_to_dashboard() -> RedirectResponse:
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/register", response_class=HTMLResponse)
def registration_page(request: Request):
    if request.session.get("user_id"):
        return _redirect_to_dashboard()
    return templates.TemplateResponse("register.html", {"request": request, "message": None})


@router.post("/register", response_class=HTMLResponse)
def register_user(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    role: str = Form(UserRole.STUDENT.value),
    db: Session = Depends(get_db),
):
    if request.session.get("user_id"):
        return _redirect_to_dashboard()

    if UserRepository.get_user_by_username(db, username) or UserRepository.get_user_by_email(db, email):
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "message": "Username or email already registered.",
                "message_type": "danger",
            },
        )

    try:
        selected_role = UserRole(role.strip().upper())
    except ValueError:
        selected_role = UserRole.STUDENT

    user = AuthService.register_user(db, username=username, email=email, password=password, role=selected_role)
    if not user:
        return templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "message": "Could not create account. Please try again.",
                "message_type": "danger",
            },
        )

    request.session["user_id"] = user.id
    request.session["user_role"] = user.role.value
    request.session["username"] = user.username

    return _redirect_to_dashboard()


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    if request.session.get("user_id"):
        return _redirect_to_dashboard()
    return templates.TemplateResponse("login.html", {"request": request, "message": None})


@router.post("/login", response_class=HTMLResponse)
def login_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    if request.session.get("user_id"):
        return _redirect_to_dashboard()

    user = AuthService.authenticate_user(db, username=username, password=password)
    if not user:
        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "message": "Invalid username or password.",
                "message_type": "danger",
            },
        )

    request.session["user_id"] = user.id
    request.session["user_role"] = user.role.value
    request.session["username"] = user.username

    return _redirect_to_dashboard()


@router.get("/logout")
def logout_user(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(request: Request, current_user=Depends(get_current_user)):
    if current_user.role == UserRole.TEACHER:
        return RedirectResponse(url="/teacher/dashboard", status_code=status.HTTP_303_SEE_OTHER)

    return RedirectResponse(url="/student/dashboard", status_code=status.HTTP_303_SEE_OTHER)


@auth_api_router.post("/register")
def api_register(user_data: dict, db: Session = Depends(get_db)):
    if UserRepository.get_user_by_username(db, user_data.get("username")) or UserRepository.get_user_by_email(db, user_data.get("email")):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username or email already registered")

    role_value = str(user_data.get("role", UserRole.STUDENT.value)).strip().upper()
    role = UserRole(role_value)
    user = AuthService.register_user(
        db,
        username=user_data.get("username"),
        email=user_data.get("email"),
        password=user_data.get("password"),
        role=role,
    )
    if not user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to create user")

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role.value,
    }


@auth_api_router.post("/login")
def api_login(login_data: dict, db: Session = Depends(get_db)):
    user = AuthService.authenticate_user(db, login_data.get("username"), login_data.get("password"))
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role.value,
    }
