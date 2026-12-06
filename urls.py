"""
失主 - 社交功能子路由
app_name = 'social' 定义命名空间，与视图中的 redirect('social:xxx') 对应
"""
from django.urls import path

from . import views

app_name = 'social'

urlpatterns = [
    # ---- 个人主页与资料 ----
    path('profile/<int:user_id>/', views.profile, name='profile'),          # 个人主页
    path('profile/edit/', views.profile_edit, name='profile_edit'),         # 编辑头像签名

    # ---- 动态广场（说说）----
    path('moments/', views.moments, name='moments'),                        # 动态流
    path('moments/<int:moment_id>/like/', views.moment_like, name='moment_like'),      # 点赞
    path('moments/<int:moment_id>/comment/', views.moment_comment, name='moment_comment'),  # 评论
    path('moments/<int:moment_id>/delete/', views.moment_delete, name='moment_delete'),    # 删除说说

    # ---- 个人相册 ----
    # 相册上传在 albums 视图的 POST 分支中处理，无需单独路由
    path('albums/', views.albums, name='albums'),                          # 我的相册（含上传）
    path('albums/<int:photo_id>/delete/', views.album_delete, name='album_delete'),     # 删除照片

    # ---- 公共论坛 ----
    path('forum/', views.forum, name='forum'),                             # 帖子列表
    path('forum/post/', views.forum_post, name='forum_post'),              # 发布新帖
    path('forum/<int:post_id>/', views.forum_detail, name='forum_detail'), # 帖子详情
    path('forum/<int:post_id>/reply/', views.forum_reply, name='forum_reply'),          # 发表回复

    # ---- 私信 ----
    path('messages/', views.message_list, name='messages'),                # 会话列表
    path('messages/<int:user_id>/', views.chat, name='chat'),              # 聊天窗口
    path('messages/send/<int:user_id>/', views.message_send, name='message_send'),      # 发送消息
]
