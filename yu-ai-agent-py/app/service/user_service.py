"""
用户服务层
提供用户相关的业务逻辑
"""
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime
import hashlib
from ..db.models.user import User
from loguru import logger


class UserService:
    """用户服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def _hash_password(self, password: str) -> str:
        """
        密码加密
        
        Args:
            password: 原始密码
            
        Returns:
            加密后的密码
        """
        # 使用 SHA-256 加密（生产环境建议使用 bcrypt 或 argon2）
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_user(self, username: str, password: str, email: str = None, phone: str = None) -> User:
        """
        创建用户
        
        Args:
            username: 用户名
            password: 密码
            email: 邮箱
            phone: 手机号
            
        Returns:
            创建的用户对象
            
        Raises:
            ValueError: 用户名已存在
        """
        # 检查用户名是否已存在
        existing_user = self.db.query(User).filter(User.username == username).first()
        if existing_user:
            logger.warning(f"用户名已存在：{username}")
            raise ValueError(f"用户名 '{username}' 已存在")
        
        # 创建新用户
        user = User(
            username=username,
            password=self._hash_password(password),
            email=email,
            phone=phone,
            is_active=True
        )
        
        try:
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            logger.info(f"创建用户成功：{username}")
            return user
        except IntegrityError as e:
            self.db.rollback()
            logger.error(f"创建用户失败：{e}")
            raise ValueError("创建用户失败，用户名可能已存在")
    
    def authenticate_user(self, username: str, password: str) -> User:
        """
        验证用户登录
        
        Args:
            username: 用户名
            password: 密码
            
        Returns:
            验证成功的用户对象
            
        Raises:
            ValueError: 用户名或密码错误
        """
        user = self.db.query(User).filter(User.username == username).first()
        
        if not user:
            logger.warning(f"用户不存在：{username}")
            raise ValueError("用户名不存在")
        
        if not user.is_active:
            logger.warning(f"用户已禁用：{username}")
            raise ValueError("账户已被禁用")
        
        # 验证密码
        if user.password != self._hash_password(password):
            logger.warning(f"密码错误：{username}")
            raise ValueError("密码错误")
        
        logger.info(f"用户登录成功：{username}")
        return user
    
    def get_user_by_username(self, username: str) -> User:
        """
        根据用户名查询用户
        
        Args:
            username: 用户名
            
        Returns:
            用户对象或 None
        """
        return self.db.query(User).filter(User.username == username).first()
    
    def delete_user(self, username: str, password: str) -> bool:
        """
        删除用户
        
        Args:
            username: 用户名
            password: 密码（需要验证）
            
        Returns:
            是否删除成功
            
        Raises:
            ValueError: 用户不存在或密码错误
        """
        user = self.get_user_by_username(username)
        
        if not user:
            logger.warning(f"用户不存在：{username}")
            raise ValueError("用户不存在")
        
        # 验证密码
        if user.password != self._hash_password(password):
            logger.warning(f"删除用户密码错误：{username}")
            raise ValueError("密码错误")
        
        try:
            self.db.delete(user)
            self.db.commit()
            logger.info(f"删除用户成功：{username}")
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"删除用户失败：{e}")
            raise ValueError("删除用户失败")
    
    def update_user(self, username: str, **kwargs) -> User:
        """
        更新用户信息
        
        Args:
            username: 用户名
            **kwargs: 要更新的字段
            
        Returns:
            更新后的用户对象
        """
        user = self.get_user_by_username(username)
        
        if not user:
            raise ValueError("用户不存在")
        
        # 更新允许的字段
        allowed_fields = ['email', 'phone', 'is_active']
        for field, value in kwargs.items():
            if field in allowed_fields:
                setattr(user, field, value)
        
        user.updated_at = datetime.now()
        
        try:
            self.db.commit()
            self.db.refresh(user)
            logger.info(f"更新用户成功：{username}")
            return user
        except Exception as e:
            self.db.rollback()
            logger.error(f"更新用户失败：{e}")
            raise ValueError("更新用户失败")
    
    def change_password(self, username: str, old_password: str, new_password: str) -> User:
        """
        修改密码
        
        Args:
            username: 用户名
            old_password: 旧密码
            new_password: 新密码
            
        Returns:
            更新后的用户对象
            
        Raises:
            ValueError: 用户不存在、旧密码错误或验证失败
        """
        user = self.get_user_by_username(username)
        
        if not user:
            logger.warning(f"用户不存在：{username}")
            raise ValueError("用户不存在")
        
        # 验证旧密码
        if user.password != self._hash_password(old_password):
            logger.warning(f"旧密码错误：{username}")
            raise ValueError("当前密码错误")
        
        # 更新密码
        user.password = self._hash_password(new_password)
        user.updated_at = datetime.now()
        
        try:
            self.db.commit()
            self.db.refresh(user)
            logger.info(f"修改密码成功：{username}")
            return user
        except Exception as e:
            self.db.rollback()
            logger.error(f"修改密码失败：{e}")
            raise ValueError("修改密码失败")
