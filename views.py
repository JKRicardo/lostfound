"""
社交应用的视图逻辑
包含：个人主页/资料编辑、朋友圈说说（发布/点赞/评论/删除）、相册、
      论坛（列表/详情/发帖/回复）、私信（会话列表/聊天窗口/发送）

权限约定：
1. 需要登录的写操作统一用 @login_required(login_url='info:login')，复用现有登录页；
2. 编辑/删除只放行作者本人；
3. 私信不能发给自己，聊天窗口只展示当前用户参与的对话。
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .forms import (
    ProfileForm, MomentForm, MomentCommentForm, PhotoForm,
    ForumPostForm, ForumCommentForm, MessageForm,
)
from .models import (
    Profile, Moment, MomentLike, MomentComment, Photo,
    ForumPost, ForumComment, Message,
)


PAGE_SIZE = 10   # 每页条数，与失物招领列表保持一致


# ========== 一、个人主页与资料 ==========
def profile(request, user_id):
    """个人主页：横幅 + 签名 + 统计 + 失物信息 + 说说 + 相册，游客也可浏览"""
    user = get_object_or_404(User, id=user_id)
    # 反向查询现有 Item（info 应用无需改动），切片用于页面展示
    items = user.item_set.all()[:6]              # 最近 6 条失物信息
    moments = user.moments.all()[:6]             # 最近 6 条说说
    photos = user.photos.all()[:12]              # 相册前 12 张
    # 顶部大数字统计（独立计数，不受切片影响）
    total_items = user.item_set.count()
    claimed_items = user.item_set.filter(status='claimed').count()
    moment_count = user.moments.count()
    photo_count = user.photos.count()
    context = {
        'profile_user': user,
        'profile': getattr(user, 'profile', None),  # 兼容老用户未建 Profile 的情况
        'items': items,
        'moments': moments,
        'photos': photos,
        'total_items': total_items,
        'claimed_items': claimed_items,
        'moment_count': moment_count,
        'photo_count': photo_count,
        'title': user.username + ' 的主页',
    }
    return render(request, 'social/profile.html', context)


@login_required(login_url='info:login')
def profile_edit(request):
    """编辑头像与个性签名，保存到当前登录用户的 Profile"""
    profile_obj, created = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile_obj)
        if form.is_valid():
            form.save()
            messages.success(request, '资料已更新。')
            return redirect('social:profile', user_id=request.user.id)
        messages.error(request, '资料填写有误，请检查后重试。')
    else:
        form = ProfileForm(instance=profile_obj)
    return render(request, 'social/profile_edit.html', {'form': form, 'title': '编辑资料'})


# ========== 二、朋友圈说说 ==========
def moments(request):
    """公共动态流：展示所有说说，登录用户可在顶部发布"""
    if request.user.is_authenticated and request.method == 'POST':
        form = MomentForm(request.POST, request.FILES)
        if form.is_valid():
            moment = form.save(commit=False)
            moment.author = request.user          # 作者强制取当前用户，防伪造
            moment.save()
            messages.success(request, '说说发布成功。')
            return redirect('social:moments')
        messages.error(request, '说说内容有误，请检查后重试。')
    else:
        form = MomentForm()

    all_moments = Moment.objects.select_related('author').all()
    paginator = Paginator(all_moments, PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get('page'))
    context = {
        'page_obj': page_obj,
        'form': form,
        'comment_form': MomentCommentForm(),
        'title': '校园朋友圈',
    }
    return render(request, 'social/moments.html', context)


@login_required(login_url='info:login')
@require_POST
def moment_like(request, moment_id):
    """点赞/取消点赞：同一用户同一说说只能有一条点赞（唯一约束 + get_or_create）"""
    moment = get_object_or_404(Moment, id=moment_id)
    like, created = MomentLike.objects.get_or_create(moment=moment, user=request.user)
    if created:
        messages.success(request, '已点赞。')
    else:
        like.delete()                              # 再次点击 = 取消点赞
        messages.info(request, '已取消点赞。')
    return redirect(request.POST.get('next', '/moments/') or 'social:moments')


@login_required(login_url='info:login')
@require_POST
def moment_comment(request, moment_id):
    """对说说发表评论"""
    moment = get_object_or_404(Moment, id=moment_id)
    form = MomentCommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.moment = moment
        comment.author = request.user
        comment.save()
        messages.success(request, '评论成功。')
    else:
        messages.error(request, '评论内容不能为空。')
    return redirect('social:moments')


@login_required(login_url='info:login')
@require_POST
def moment_delete(request, moment_id):
    """删除说说：仅作者本人可删"""
    moment = get_object_or_404(Moment, id=moment_id)
    if moment.author != request.user:
        messages.error(request, '权限不足，只能删除自己发布的说说。')
        return redirect('social:moments')
    moment.delete()
    messages.success(request, '说说已删除。')
    return redirect('social:moments')


# ========== 三、个人相册 ==========
@login_required(login_url='info:login')
def albums(request):
    """我的相册 + 上传照片"""
    if request.method == 'POST':
        form = PhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.user = request.user
            photo.save()
            messages.success(request, '照片已上传。')
            return redirect('social:albums')
        messages.error(request, '照片上传失败，请检查格式与大小。')
    else:
        form = PhotoForm()
    photos = request.user.photos.all()
    paginator = Paginator(photos, PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'social/albums.html', {
        'form': form, 'page_obj': page_obj, 'title': '我的相册',
    })


@login_required(login_url='info:login')
@require_POST
def album_delete(request, photo_id):
    """删除照片：仅照片所属用户可删"""
    photo = get_object_or_404(Photo, id=photo_id)
    if photo.user != request.user:
        messages.error(request, '权限不足，只能删除自己的照片。')
        return redirect('social:albums')
    photo.delete()
    messages.success(request, '照片已删除。')
    return redirect('social:albums')


# ========== 四、公共论坛 ==========
def forum(request):
    """论坛列表，支持按板块筛选"""
    category = request.GET.get('category', '').strip()
    posts = ForumPost.objects.select_related('author').all()
    if category:
        posts = posts.filter(category=category)
    paginator = Paginator(posts, PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'social/forum.html', {
        'page_obj': page_obj,
        'category': category,
        'category_choices': ForumPost.CATEGORY_CHOICES,
        'title': '校园论坛',
    })


@login_required(login_url='info:login')
def forum_post(request):
    """发布论坛帖子"""
    if request.method == 'POST':
        form = ForumPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, '帖子发布成功。')
            return redirect('social:forum_detail', post_id=post.id)
        messages.error(request, '帖子内容有误，请检查后重试。')
    else:
        form = ForumPostForm()
    return render(request, 'social/forum_post.html', {'form': form, 'title': '发布帖子'})


def forum_detail(request, post_id):
    """帖子详情 + 回复列表，游客可浏览"""
    post = get_object_or_404(ForumPost, id=post_id)
    context = {
        'post': post,
        'comments': post.comments.select_related('author').all(),
        'form': ForumCommentForm(),
        'title': post.title,
    }
    return render(request, 'social/forum_detail.html', context)


@login_required(login_url='info:login')
@require_POST
def forum_reply(request, post_id):
    """回复论坛帖子"""
    post = get_object_or_404(ForumPost, id=post_id)
    form = ForumCommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        messages.success(request, '回复成功。')
    else:
        messages.error(request, '回复内容不能为空。')
    return redirect('social:forum_detail', post_id=post.id)


# ========== 五、私信 ==========
@login_required(login_url='info:login')
def message_list(request):
    """会话列表：找出所有与当前用户有过私信往来的人，按最后一条时间倒序
    注意：函数名不能叫 messages，否则会覆盖 django.contrib.messages 模块"""
    # 用双向查询取所有相关私信，再在 Python 中按联系人分组
    all_msgs = Message.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user)
    ).select_related('sender', 'receiver')
    partners = {}                                   # user_id -> (user, last_message)
    for msg in all_msgs:
        partner = msg.receiver if msg.sender_id == request.user.id else msg.sender
        if partner.id not in partners or msg.created_at > partners[partner.id][1].created_at:
            partners[partner.id] = (partner, msg)
    conversations = sorted(
        partners.values(), key=lambda x: x[1].created_at, reverse=True
    )
    return render(request, 'social/messages.html', {
        'conversations': conversations, 'title': '私信',
    })


@login_required(login_url='info:login')
def chat(request, user_id):
    """与指定用户的聊天窗口：展示双向聊天记录 + 发送框"""
    partner = get_object_or_404(User, id=user_id)
    if partner == request.user:
        messages.error(request, '不能和自己私信。')
        return redirect('social:messages')

    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.sender = request.user
            msg.receiver = partner
            msg.save()
            messages.success(request, '私信已发送。')
            return redirect('social:chat', user_id=partner.id)
        messages.error(request, '私信内容不能为空。')
    else:
        form = MessageForm()

    # 双向查询：我发给对方 + 对方发给我的，按时间正序呈现完整对话
    conversation = Message.objects.filter(
        Q(sender=request.user, receiver=partner) |
        Q(sender=partner, receiver=request.user)
    ).select_related('sender', 'receiver')
    # 把对方发来的未读消息标记为已读
    conversation.filter(receiver=request.user, is_read=False).update(is_read=True)

    return render(request, 'social/chat.html', {
        'partner': partner,
        'conversation': conversation,
        'form': form,
        'title': '与 ' + partner.username + ' 的私信',
    })


@login_required(login_url='info:login')
@require_POST
def message_send(request, user_id):
    """发送消息（独立 POST 接口，供聊天页表单使用）"""
    receiver = get_object_or_404(User, id=user_id)
    if receiver == request.user:
        messages.error(request, '不能给自己发私信。')
        return redirect('social:messages')
    form = MessageForm(request.POST)
    if form.is_valid():
        msg = form.save(commit=False)
        msg.sender = request.user
        msg.receiver = receiver
        msg.save()
        messages.success(request, '私信已发送。')
    else:
        messages.error(request, '私信内容不能为空。')
    return redirect('social:chat', user_id=receiver.id)
