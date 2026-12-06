"""
社交应用配置类
作用：在应用启动时自动加载 signals.py，实现"用户注册后自动创建 Profile"
"""
from django.apps import AppConfig


class SocialConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'social'
    verbose_name = '社交功能'

    def ready(self):
        """Django 启动应用时自动导入信号模块（只需 import，注册逻辑在 signals.py 内）"""
        import social.signals  # noqa: F401
