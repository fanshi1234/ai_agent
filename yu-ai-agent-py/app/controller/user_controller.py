"""
用户管理 API 控制器
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
from loguru import logger
import jwt
from datetime import datetime, timedelta
from ..db import SessionLocal
from ..service.user_service import UserService

router = APIRouter(prefix="/user", tags=["用户管理"])

# JWT 配置
SECRET_KEY = "your-secret-key-change-in-production"  # 生产环境应使用环境变量
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 天

# HTTP Bearer 认证
security = HTTPBearer()


# 请求模型
class UserRegisterRequest(BaseModel):
    username: str
    password: str
    email: Optional[str] = None
    phone: Optional[str] = None


class UserLoginRequest(BaseModel):
    username: str
    password: str


class UserDeleteRequest(BaseModel):
    username: str
    password: str


class ChangePasswordRequest(BaseModel):
    username: str
    old_password: str
    new_password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    username: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: Optional[str] = None
    phone: Optional[str] = None
    is_active: bool
    created_at: datetime


# 依赖项：获取数据库会话
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 依赖项：验证 JWT token
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db = Depends(get_db)
):
    """验证 JWT token 并获取当前用户"""
    token = credentials.credentials
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        
        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的认证信息"
            )
        
        user_service = UserService(db)
        user = user_service.get_user_by_username(username)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户不存在"
            )
        
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token 已过期"
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的 Token"
        )


# 生成 JWT token
def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


@router.post("/register", response_model=UserResponse, summary="用户注册")
async def register_user(request: UserRegisterRequest, db = Depends(get_db)):
    """
    用户注册
    
    - **username**: 用户名（必填）
    - **password**: 密码（必填）
    - **email**: 邮箱（可选）
    - **phone**: 手机号（可选）
    """
    try:
        user_service = UserService(db)
        user = user_service.create_user(
            username=request.username,
            password=request.password,
            email=request.email,
            phone=request.phone
        )
        
        logger.info(f"用户注册成功：{user.username}")
        
        return UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            phone=user.phone,
            is_active=user.is_active,
            created_at=user.created_at
        )
    except ValueError as e:
        logger.error(f"用户注册失败：{e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=TokenResponse, summary="用户登录")
async def login_user(request: UserLoginRequest, db = Depends(get_db)):
    """
    用户登录
    
    - **username**: 用户名
    - **password**: 密码
    
    返回 JWT Token
    """
    try:
        user_service = UserService(db)
        user = user_service.authenticate_user(
            username=request.username,
            password=request.password
        )
        
        # 生成 JWT token
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.username},
            expires_delta=access_token_expires
        )
        
        logger.info(f"用户登录成功：{user.username}")
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            username=user.username
        )
    except ValueError as e:
        logger.error(f"用户登录失败：{e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@router.delete("/delete", summary="删除账户")
async def delete_account(
    request: UserDeleteRequest,
    db = Depends(get_db)
):
    """
    删除账户
    
    - **username**: 用户名
    - **password**: 密码（需要验证）
    """
    try:
        user_service = UserService(db)
        success = user_service.delete_user(
            username=request.username,
            password=request.password
        )
        
        if success:
            logger.info(f"账户删除成功：{request.username}")
            return {"message": f"账户 '{request.username}' 已删除"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="删除账户失败"
            )
    except ValueError as e:
        logger.error(f"账户删除失败：{e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/me", response_model=UserResponse, summary="获取当前用户信息")
async def get_current_user_info(
    current_user = Depends(get_current_user)
):
    """获取当前登录用户的信息"""
    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        phone=current_user.phone,
        is_active=current_user.is_active,
        created_at=current_user.created_at
    )


@router.post("/change-password", summary="修改密码")
async def change_password(
    request: ChangePasswordRequest,
    db = Depends(get_db)
):
    """
    修改密码
    
    - **username**: 用户名
    - **old_password**: 当前密码
    - **new_password**: 新密码
    """
    try:
        user_service = UserService(db)
        user_service.change_password(
            username=request.username,
            old_password=request.old_password,
            new_password=request.new_password
        )
        
        logger.info(f"修改密码成功：{request.username}")
        
        return {"message": "密码修改成功"}
    except ValueError as e:
        logger.error(f"修改密码失败：{e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
