"""
Django 项目全局配置文件 —— 校园失物招领网站（课程设计）
默认数据库：SQLite（本地开发开箱即用）
MySQL 切换方案见第二步文档的备用配置
"""
from pathlib import Path

# 项目根目录：即 manage.py 所在目录
BASE_DIR = Path(__file__).resolve().parent.parent

# 安全密钥：保留 Django 自动生成的值，切勿提交到公开仓库
SECRET_KEY = 'django-insecure-1#ta826kmew#-+m_=+3xy!7md0vx0a-nmidd7y3qoc2r7*xgx*'

# 调试模式：开发阶段为 True，报错信息更详细；上线前必须改为 False
DEBUG = True

# 允许访问的主机：本地开发只允许回环地址
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']

# 已安装应用列表
INSTALLED_APPS = [
    'django.contrib.admin',           # 管理员后台
    'django.contrib.auth',            # 原生用户认证系统（使用 Django 自带 User）
    'django.contrib.contenttypes',    # 内容类型框架
    'django.contrib.sessions',        # 会话支持
    'django.contrib.messages',        # 消息提示框架
    'django.contrib.staticfiles',     # 静态文件管理
    'info',                           # 失物招领业务应用（原有，不动）
    'social',                         # 新增：社交应用（个人主页/朋友圈/论坛/私信/相册）
]

# 中间件配置：其中 CsrfViewMiddleware 负责全局 CSRF 防护，切勿删除
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',   # CSRF 安全验证
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# 根路由配置文件
ROOT_URLCONF = 'CampusLostFound.urls'

# 模板配置：DIRS 指向项目根目录下的全局 templates 文件夹
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',  # 模板中可直接使用 request
                'django.contrib.auth.context_processors.auth',  # 模板中可直接使用 user
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# WSGI 入口
WSGI_APPLICATION = 'CampusLostFound.wsgi.application'

# ========== 数据库配置：默认 SQLite ==========
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',   # 数据库文件放在项目根目录
    }
}

# 密码强度校验规则（Django 原生，课程作业保留默认即可）
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# 国际化与本地化：简体中文 + 上海时区
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True   # 以 UTC 存储、按上海时区显示，Django 规范做法

# ========== 静态文件配置 ==========
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']   # 开发时静态文件来源目录
# collectstatic 命令会把所有静态文件收集到此目录（部署时使用）
STATIC_ROOT = BASE_DIR / 'staticfiles'

# ========== 媒体文件（用户上传图片）配置 ==========
MEDIA_URL = '/media/'                 # 浏览器访问前缀
MEDIA_ROOT = BASE_DIR / 'media'       # 服务器实际存储目录

# 主键类型：Django 3.2+ 推荐的默认大整数主键
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
