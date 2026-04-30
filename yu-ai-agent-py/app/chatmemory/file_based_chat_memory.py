import os
import pickle
from typing import List, Dict, Any


class FileBasedChatMemory:
    """
    基于文件持久化的对话记忆
    """
    
    def __init__(self, dir: str):
        """
        构造对象时，指定文件保存目录
        
        Args:
            dir: 文件保存目录
        """
        self.BASE_DIR = dir
        # 确保目录存在
        os.makedirs(dir, exist_ok=True)
    
    def add(self, conversation_id: str, messages: List[Dict[str, Any]]):
        """
        添加消息到对话记忆
        
        Args:
            conversation_id: 对话 ID
            messages: 消息列表
        """
        conversation_messages = self._get_or_create_conversation(conversation_id)
        conversation_messages.extend(messages)
        self._save_conversation(conversation_id, conversation_messages)
    
    def get(self, conversation_id: str) -> List[Dict[str, Any]]:
        """
        获取对话记忆
        
        Args:
            conversation_id: 对话 ID
            
        Returns:
            消息列表
        """
        return self._get_or_create_conversation(conversation_id)
    
    def clear(self, conversation_id: str):
        """
        清空对话记忆
        
        Args:
            conversation_id: 对话 ID
        """
        file_path = self._get_conversation_file(conversation_id)
        if os.path.exists(file_path):
            os.remove(file_path)
    
    def _get_or_create_conversation(self, conversation_id: str) -> List[Dict[str, Any]]:
        """
        获取或创建对话
        
        Args:
            conversation_id: 对话 ID
            
        Returns:
            消息列表
        """
        file_path = self._get_conversation_file(conversation_id)
        messages = []
        if os.path.exists(file_path):
            try:
                with open(file_path, 'rb') as f:
                    messages = pickle.load(f)
            except Exception as e:
                print(f"Error loading conversation: {e}")
        return messages
    
    def _save_conversation(self, conversation_id: str, messages: List[Dict[str, Any]]):
        """
        保存对话
        
        Args:
            conversation_id: 对话 ID
            messages: 消息列表
        """
        file_path = self._get_conversation_file(conversation_id)
        try:
            with open(file_path, 'wb') as f:
                pickle.dump(messages, f)
        except Exception as e:
            print(f"Error saving conversation: {e}")
    
    def _get_conversation_file(self, conversation_id: str) -> str:
        """
        获取对话文件路径
        
        Args:
            conversation_id: 对话 ID
            
        Returns:
            文件路径
        """
        return os.path.join(self.BASE_DIR, f"{conversation_id}.pkl")
