"""
信号处理器：用户注册后自动创建对应的 Profile
这样任何页面都能安全地访问 user.profile，无需判断 Profile 是否存在
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User

from .models import Profile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """每当新建一个 User，就自动创建一条关联的 Profile 记录"""
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """User 保存时顺带保存 Profile；用 hasattr 兼容迁移前已存在的老用户"""
    if hasattr(instance, 'profile'):
        instance.profile.save()
