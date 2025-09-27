import os
import sys

def get_project_root():
    """获取项目根目录"""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_resource_path(relative_path):
    """获取资源文件的完整路径"""
    full_path = os.path.join(get_project_root(), "src", "resources", relative_path)
    # 确保目录存在
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    return full_path