"""
社交应用的表单校验模块
包含：ProfileForm 资料、MomentForm 说说、MomentCommentForm 评论、
      PhotoForm 相册、ForumPostForm 论坛帖、ForumCommentForm 回复、MessageForm 私信
所有表单均带 Bootstrap 5 样式与中文校验提示
"""
from django import forms

from .models import (
    Profile, Moment, MomentComment, Photo,
    ForumPost, ForumComment, Message,
)


# ========== 1. 个人资料表单 ==========
class ProfileForm(forms.ModelForm):
    """编辑头像与个性签名"""

    class Meta:
        model = Profile
        fields = ['avatar', 'bio']
        widgets = {
            'avatar': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': 'image/jpeg,image/png'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': '写一句个性签名吧'}),
        }
        labels = {'avatar': '头像', 'bio': '个性签名'}
        help_texts = {'avatar': '选填，仅支持 jpg/jpeg/png，不超过 5MB'}


# ========== 2. 说说表单 ==========
class MomentForm(forms.ModelForm):
    """发布说说：文字必填，配图可选单张"""

    class Meta:
        model = Moment
        fields = ['content', 'image']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 4,
                'placeholder': '此刻在想什么？',
            }),
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control', 'accept': 'image/jpeg,image/png',
            }),
        }
        labels = {'content': '说说内容', 'image': '配图（选填）'}
        error_messages = {'content': {'required': '说说内容不能为空'}}

    def clean_content(self):
        content = self.cleaned_data.get('content', '').strip()
        if len(content) < 2:
            raise forms.ValidationError('说说太短了，请至少输入 2 个字。')
        return content


# ========== 3. 说说评论表单 ==========
class MomentCommentForm(forms.ModelForm):
    class Meta:
        model = MomentComment
        fields = ['content']
        widgets = {
            'content': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': '说点什么……',
            }),
        }
        labels = {'content': '评论'}
        error_messages = {'content': {'required': '评论内容不能为空'}}


# ========== 4. 相册照片表单 ==========
class PhotoForm(forms.ModelForm):
    class Meta:
        model = Photo
        fields = ['image', 'caption']
        widgets = {
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control', 'accept': 'image/jpeg,image/png',
            }),
            'caption': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': '给照片加一句说明（选填）',
            }),
        }
        labels = {'image': '选择照片', 'caption': '照片说明'}


# ========== 5. 论坛帖子表单 ==========
class ForumPostForm(forms.ModelForm):
    class Meta:
        model = ForumPost
        fields = ['title', 'category', 'content']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': '给帖子起个标题',
            }),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'content': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 6, 'placeholder': '写下你想讨论的内容',
            }),
        }
        labels = {'title': '标题', 'category': '板块', 'content': '正文'}
        error_messages = {
            'title': {'required': '标题不能为空'},
            'content': {'required': '正文不能为空'},
        }

    def clean_title(self):
        title = self.cleaned_data.get('title', '').strip()
        if len(title) < 4:
            raise forms.ValidationError('标题太短了，请至少输入 4 个字。')
        return title


# ========== 6. 论坛回复表单 ==========
class ForumCommentForm(forms.ModelForm):
    class Meta:
        model = ForumComment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3, 'placeholder': '写下你的回复',
            }),
        }
        labels = {'content': '回复内容'}
        error_messages = {'content': {'required': '回复内容不能为空'}}


# ========== 7. 私信表单 ==========
class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3, 'placeholder': '写下想对 TA 说的话……',
            }),
        }
        labels = {'content': '私信内容'}
        error_messages = {'content': {'required': '私信内容不能为空'}}

    def clean_content(self):
        content = self.cleaned_data.get('content', '').strip()
        if not content:
            raise forms.ValidationError('私信内容不能为空。')
        return content
