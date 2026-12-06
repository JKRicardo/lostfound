"""
社交应用的数据模型（共 8 张表）
包含：用户资料 Profile、说说 Moment、点赞 MomentLike、评论 MomentComment、
      相册 Photo、论坛帖 ForumPost、论坛回复 ForumComment、私信 Message

设计原则：
1. 不新建用户表，全部关联 Django 原生 User；
2. 图片校验器直接复用 info.models 中的函数，保持 jpg/png + 5MB 规则统一；
3. info 应用的 Item 模型一行不改，个人主页通过 publisher 反向查询其发布的失物信息。
"""
from django.conf import settings
from django.db import models

# 复用现有失物招领应用的图片校验器（不重复造轮子，规则统一）
from info.models import validate_image_extension, validate_image_size


# ========== 1. 用户资料表：头像 + 个性签名 ==========
class Profile(models.Model):
    """与原生 User 一对一关联，扩展头像与个人简介"""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',          # 通过 user.profile 反向访问
        verbose_name='关联用户',
    )
    avatar = models.ImageField(
        '头像',
        upload_to='avatars/',            # 上传到 media/avatars/
        blank=True, null=True,           # 允许不传，模板显示默认头像
        validators=[validate_image_extension, validate_image_size],
        help_text='选填，仅支持 jpg/jpeg/png，单张不超过 5MB',
    )
    bio = models.TextField(
        '个性签名', max_length=200,
        blank=True, default='这个人很佛系，什么都没有留下……',
        help_text='最多 200 字',
    )
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '用户资料'
        verbose_name_plural = '用户资料'

    def __str__(self):
        return '%s 的资料' % self.user.username


# ========== 2. 说说表（朋友圈动态）==========
class Moment(models.Model):
    """一条图文说说：文字必填，配图可选（单张）"""

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='moments',          # user.moments 取该用户所有说说
        verbose_name='发布者',
    )
    content = models.TextField('说说内容', max_length=500)
    image = models.ImageField(
        '配图',
        upload_to='moments/',            # 上传到 media/moments/
        blank=True, null=True,           # 可选单张配图
        validators=[validate_image_extension, validate_image_size],
    )
    created_at = models.DateTimeField('发布时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        ordering = ['-created_at']       # 动态流默认最新在前
        verbose_name = '说说'
        verbose_name_plural = '说说'

    def __str__(self):
        return '%s 的说说：%s' % (self.author.username, self.content[:20])


# ========== 3. 点赞表 ==========
class MomentLike(models.Model):
    """记录谁赞了哪条说说；用唯一约束防止同一人重复点赞"""

    moment = models.ForeignKey(
        Moment, on_delete=models.CASCADE,
        related_name='likes',            # moment.likes 取所有点赞
        verbose_name='被点赞的说说',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='liked_moments',    # user.liked_moments 取该用户点过的赞
        verbose_name='点赞人',
    )
    created_at = models.DateTimeField('点赞时间', auto_now_add=True)

    class Meta:
        # 核心约束：同一用户对同一条说说只能有一条点赞记录
        constraints = [
            models.UniqueConstraint(
                fields=['moment', 'user'], name='unique_moment_like'
            )
        ]
        verbose_name = '说说点赞'
        verbose_name_plural = '说说点赞'

    def __str__(self):
        return '%s 赞了 %s' % (self.user.username, self.moment_id)


# ========== 4. 说说评论表 ==========
class MomentComment(models.Model):
    """一条说说下的评论"""

    moment = models.ForeignKey(
        Moment, on_delete=models.CASCADE,
        related_name='comments',         # moment.comments 取所有评论
        verbose_name='所属说说',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='moment_comments',
        verbose_name='评论人',
    )
    content = models.TextField('评论内容', max_length=200)
    created_at = models.DateTimeField('评论时间', auto_now_add=True)

    class Meta:
        ordering = ['created_at']        # 评论按时间正序，先发在前
        verbose_name = '说说评论'
        verbose_name_plural = '说说评论'

    def __str__(self):
        return '%s 评论：%s' % (self.author.username, self.content[:20])


# ========== 5. 个人相册表 ==========
class Photo(models.Model):
    """用户上传的个人照片"""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='photos',           # user.photos 取该用户所有照片
        verbose_name='所属用户',
    )
    image = models.ImageField(
        '照片',
        upload_to='albums/',             # 上传到 media/albums/
        validators=[validate_image_extension, validate_image_size],
    )
    caption = models.CharField('照片说明', max_length=100, blank=True)
    upload_time = models.DateTimeField('上传时间', auto_now_add=True)

    class Meta:
        ordering = ['-upload_time']
        verbose_name = '相册照片'
        verbose_name_plural = '相册照片'

    def __str__(self):
        return '%s 的照片：%s' % (self.user.username, self.caption or self.image.name)


# ========== 6. 论坛帖子表 ==========
class ForumPost(models.Model):
    """公共讨论板块的帖子，区别于失物招领信息"""

    # 板块分类：4 个选项
    CATEGORY_CHOICES = [
        ('chat', '校园闲聊'),
        ('study', '学习交流'),
        ('help', '互助问答'),
        ('other', '其他'),
    ]

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='forum_posts',
        verbose_name='发帖人',
    )
    title = models.CharField('帖子标题', max_length=100)
    content = models.TextField('帖子正文')
    category = models.CharField(
        '所属板块', max_length=20, choices=CATEGORY_CHOICES, default='chat'
    )
    created_at = models.DateTimeField('发帖时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = '论坛帖子'
        verbose_name_plural = '论坛帖子'

    def __str__(self):
        return self.title


# ========== 7. 论坛回复表 ==========
class ForumComment(models.Model):
    """论坛帖子下的回复"""

    post = models.ForeignKey(
        ForumPost, on_delete=models.CASCADE,
        related_name='comments',         # post.comments 取所有回复
        verbose_name='所属帖子',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='forum_comments',
        verbose_name='回复人',
    )
    content = models.TextField('回复内容', max_length=200)
    created_at = models.DateTimeField('回复时间', auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = '论坛回复'
        verbose_name_plural = '论坛回复'

    def __str__(self):
        return '%s 回复：%s' % (self.author.username, self.content[:20])


# ========== 8. 私信表 ==========
class Message(models.Model):
    """用户之间的私信；不建会话表，用 sender/receiver 双向查询呈现聊天记录"""

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_messages',    # user.sent_messages 我发出的
        verbose_name='发送者',
    )
    receiver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='received_messages',  # user.received_messages 我收到的
        verbose_name='接收者',
    )
    content = models.TextField('私信内容', max_length=500)
    is_read = models.BooleanField('是否已读', default=False)
    created_at = models.DateTimeField('发送时间', auto_now_add=True)

    class Meta:
        ordering = ['created_at']        # 聊天记录按时间正序， oldest first
        verbose_name = '私信'
        verbose_name_plural = '私信'

    def __str__(self):
        return '%s -> %s: %s' % (
            self.sender.username, self.receiver.username, self.content[:20]
        )
