<div align="center">

# DizzyBot

### 晕眩智能问诊数字平台

基于 **Vue 3 + Django + 阿里云 AI** 的全栈医疗问诊系统，集成 Live2D 虚拟形象、语音交互、RAG 智能问答、医生挂号预约等核心功能。

<br/>

![Vue](https://img.shields.io/badge/Vue-3.4-4FC08D?logo=vue.js&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-5.0-646CFF?logo=vite&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.1-092E20?logo=django&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-5.7+-4479A1?logo=mysql&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-RAG-purple)
![Live2D](https://img.shields.io/badge/Live2D-Cubism4-FF6B6B)
![PixiJS](https://img.shields.io/badge/PixiJS-8.x-FF6B6B?logo=pixijs&logoColor=white)
![AlibabaCloud](https://img.shields.io/badge/AlibabaCloud-通义千问/云通信/OSS-FF6A00?logo=alibabacloud&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue)

</div>

---

## 项目简介

DizzyBot 是一个面向**晕眩/头痛专科**的智能问诊数字平台。患者可以通过 AI 对话、语音交互、结构化问卷等方式完成病情信息采集，系统自动生成专业病历文档（PDF/Word），并支持在线预约医生。平台搭载 Live2D 虚拟形象作为"数字导诊员"，为用户带来沉浸式交互体验。

### 核心亮点

- **RAG 增强的医疗智能问答** — LangChain + ChromaDB 向量检索 + 通义千问大模型，回答专业可靠
- **端到端语音交互** — 阿里云 ASR 语音识别 + TTS 语音合成，实现"开口即问诊"
- **Live2D 虚拟助手** — PixiJS 8 渲染 Cubism 4 模型，表情自动循环 + 点击交互
- **智能文档生成** — 自动将问诊数据生成专业 PDF 病历和 Word 症状日记
- **医患双端系统** — 患者端 + 医生端完整业务闭环，支持挂号、查看病历、结束问诊

---

## 系统架构

```
                            ┌──────────────────────────────────┐
                            │         用户浏览器 (PC)           │
                            └───────────────┬──────────────────┘
                                            │ HTTP / WebSocket
                            ┌───────────────▼──────────────────┐
                            │   前端  Vue 3 + Vite + TDesign    │
                            │   ┌────────────────────────────┐  │
                            │   │  Live2D 虚拟形象 (PixiJS)  │  │
                            │   │  语音录制器 (Web Audio API) │  │
                            │   │  路由守卫 + JWT 状态管理     │  │
                            │   └────────────────────────────┘  │
                            └───────────────┬──────────────────┘
                                            │ Axios (Bearer Token)
                            ┌───────────────▼──────────────────┐
                            │  Django REST 后端 + JWT 中间件     │
                            │  ┌──────┐ ┌──────┐ ┌───────────┐ │
                            │  │ 用户 │ │ 医生 │ │ 问诊/挂号  │ │
                            │  │ 认证 │ │ 认证 │ │ 业务逻辑   │ │
                            │  └──┬───┘ └──┬───┘ └─────┬─────┘ │
                            └─────┼────────┼───────────┼───────┘
                                  │        │           │
              ┌───────────────────┼────────┼───────────┼──────────────────┐
              │                   │        │           │                  │
    ┌─────────▼──────┐  ┌────────▼──┐  ┌──▼────────┐  ┌──────────────────┐
    │  通义千问 LLM   │  │ 阿里云 NLS │  │  ChromaDB  │  │    阿里云 OSS    │
    │  (Qwen + RAG)  │  │ TTS / ASR  │  │  向量数据库  │  │   文件对象存储   │
    └────────────────┘  └───────────┘  └───────────┘  └──────────────────┘
```

---

## 技术栈详解

### 前端技术栈

| 技术 | 版本 | 用途 | 说明 |
|------|------|------|------|
| **Vue 3** | ^3.4.0 | 核心框架 | 采用 Composition API + `<script setup>` 语法，组件化开发 |
| **Vite 5** | ^5.0.0 | 构建工具 | 极速 HMR 热更新（< 100ms），原生 ESM 开发服务器 |
| **Vue Router 4** | ^4.3.0 | 路由管理 | 12 条路由 + 全局前置守卫 + 懒加载 |
| **Pinia** | ^2.1.0 | 状态管理 | 配合 `pinia-plugin-persistedstate` 实现 Token 持久化 |
| **TDesign Vue Next** | ^1.10.0 | UI 组件库 | 腾讯出品，企业级 Vue 3 组件库，表单/消息/模态框等 |
| **Axios** | ^1.6.0 | HTTP 客户端 | 请求/响应拦截器，自动携带 JWT Token，统一错误处理 |
| **PixiJS** | ^8.0.0 | 2D 渲染引擎 | 高性能 WebGL Canvas 渲染，驱动 Live2D 模型 |
| **pixi-live2d-display** | ^0.4.0 | Live2D SDK | Cubism 4 模型加载、表情系统、动画控制 |
| **TypeScript** | — | 类型安全 | 用于核心组件（Live2D、录音器），编译时类型检查 |
| **vue-pdf** | ^4.3.0 | PDF 预览 | 端内 PDF 文件预览功能 |

### 后端技术栈

| 技术 | 版本 | 用途 | 说明 |
|------|------|------|------|
| **Django** | 5.1 | Web 框架 | MTV 架构，ORM 数据建模，中间件管道 |
| **MySQL** | 5.7+ | 关系数据库 | 8 张业务表，UUID 主键，外键关联 |
| **LangChain** | — | LLM 编排框架 | Prompt 模板 + 会话历史管理 + 链式调用 |
| **ChromaDB** | — | 向量数据库 | 医疗知识嵌入存储，余弦相似度检索 Top-K |
| **OpenAI SDK** | — | Embedding API | 通过阿里云兼容接口调用 `text-embedding-v4` 模型 |
| **PyJWT** | — | JWT 认证 | HS256 签发/验证，7 天有效期，黑名单机制 |
| **ReportLab** | — | PDF 生成 | 程序化构建 A4 医疗病历文档，表格/样式/边框 |
| **python-docx** | — | Word 生成 | 基于模板的 Word 症状问卷填充 |
| **oss2** | — | 阿里云 OSS SDK | 文件上传/删除/URL 生成 |
| **Pillow** | — | 图像处理 | 头像 Base64 解码、EXIF 旋转校正、压缩优化 |

### 云服务集成

| 服务 | 功能 | 技术细节 |
|------|------|----------|
| **阿里云通义千问 (Qwen)** | AI 问诊对话 | 通过 OpenAI 兼容接口接入，`temperature=0.6`，流式输出 |
| **阿里云 NLS TTS** | 文本转语音 | 语音合成 `zhixiaobai` 发音人，16kHz WAV 格式 |
| **阿里云 NLS ASR** | 语音转文本 | 支持标点预测 + 逆文本正则化，16kHz WAV 输入 |
| **阿里云 OSS** | 对象存储 | 存储头像、PDF 病历、Word 问卷，生成公网访问 URL |
| **text-embedding-v4** | 文本向量化 | 1024 维向量，用于 RAG 知识检索 |

---

## 功能模块

### 1. 患者端

#### 智能问诊对话

基于 LangChain + 通义千问构建的 RAG（检索增强生成）问答系统：

- **向量知识库**：将医疗训练数据（晕眩/头痛相关知识）通过 `text-embedding-v4` 模型生成 1024 维向量，存入 ChromaDB
- **语义检索**：用户提问时，系统先将问题向量化，在 ChromaDB 中检索最相关的 2 条知识作为上下文
- **链式对话**：使用 `RunnableWithMessageHistory` 管理会话历史，支持多轮上下文连续对话
- **流式输出**：LLM 响应以流式 (streaming) 方式返回前端，逐字显示，交互体验流畅
- **病历生成**：问诊结束后，LLM 自动对问诊内容进行 50 字摘要总结

```python
# RAG 检索链路
用户输入 → text-embedding-v4 向量化 → ChromaDB Top-2 检索
       → 注入 Prompt 上下文 → 通义千问流式生成 → 前端逐字渲染
```

#### 语音交互系统

完全基于浏览器原生 Web Audio API 实现的端到端语音交互：

- **语音录制** (`AudioRecorder`)：
  - 使用 `MediaRecorder` API + `getUserMedia` 获取麦克风流
  - 音频参数：16kHz 采样率、单声道、回声消除、噪声抑制
  - **语音活动检测 (VAD)**：通过 `AnalyserNode` 实时分析频域数据，每 100ms 计算音量均值
  - 智能停止：检测到语音后静音 1.5s 自动停止；未检测到语音则 3s 后超时停止
  - WebM → WAV 格式转换：`AudioBuffer` 解码 + 手动构造 WAV 文件头（RIFF/WAVE/fmt/data）

- **语音识别 (ASR)**：录制完成后，将 WAV 音频字节流发送至阿里云 NLS ASR 接口
- **语音合成 (TTS)**：AI 回复文本通过阿里云 NLS TTS 接口合成为 WAV 音频，在浏览器端播放

#### Live2D 虚拟助手

基于 PixiJS 8 + pixi-live2d-display 构建的 3D 虚拟导诊形象：

- **模型**：使用 Cubism 4 格式的 Haru Greeter 专业模型（含 26 个动作文件）
- **渲染管线**：PIXI.Application → WebGL Canvas（500×500px，透明背景）
- **表情系统**：4 种表情（默认、开心、忧伤、吐舌）每 3 秒自动循环切换
- **交互**：Canvas 点击事件向父组件冒泡，触发环形功能菜单
- **生命周期管理**：组件挂载时异步加载模型，卸载时自动销毁 PIXI 实例和定时器
- **CSS 定位**：`fixed` 定位在屏幕右下角，`z-index: 999`，`pointer-events` 精确控制穿透

#### 环形功能菜单

点击 Live2D 虚拟助手后弹出的放射状快捷菜单：

- **菜单项**：头痛信息收集（问卷）、智能问诊、历史诊断记录
- **动画**：`cubic-bezier(0.68, -0.55, 0.265, 1.55)` 弹性缓动函数，逐项延迟 0.1s
- **视觉**：毛玻璃效果 (`backdrop-filter: blur(15px)`)，渐变背景，悬停缩放 + 阴影扩散
- **响应式**：768px 断点自适应，移动端自动调整尺寸和定位

#### 医生挂号预约

- 医生卡片网格展示（头像、姓名、年龄、性别、剩余号源）
- 一键挂号，后端实时扣减号源，防重复挂号
- 已挂号状态实时标记，支持随时取消挂号归还号源

#### 文档管理

- **PDF 病历**：使用 ReportLab 生成 A4 标准医疗文档
  - 外边框圆角矩形 + 专业蓝色主题配色
  - 患者基本信息表格 + 医患问答记录表格 + AI 情况总结
  - 中文字体支持（STSong-Light / HeiseiKakuGo-W5）
  - 问答对交替行背景色区分，提升可读性
- **Word 症状日记**：基于 python-docx 模板填充
  - 预设 `头痛日记_模板.docx` 含 11 类结构化表格
  - 自动填入患者姓名、日期、问卷答案
- **OSS 存储**：生成的文档上传至阿里云 OSS，返回公网访问 URL
- **文件列表**：支持查看/下载/删除历史文档

### 2. 医生端

- **医生注册/登录**：独立的认证体系，JWT Token + 黑名单
- **信息管理**：完善个人资料、上传头像
- **号源管理**：设置每日挂号数量上限
- **患者管理**：查看已挂号患者列表，查阅患者 PDF 病历和 Word 问卷
- **结束问诊**：完成诊断后释放挂号记录

---

## 项目结构

```
DizzyBot/
├── DizzyBot-Backend/                 # Django 后端
│   ├── manage.py
│   ├── my_new_com/                   # Django 项目配置
│   │   ├── settings.py               # 数据库/中间件/应用配置
│   │   ├── urls.py                   # 20+ RESTful API 路由
│   │   ├── wsgi.py
│   │   └── asgi.py
│   └── app01/                        # 核心业务应用
│       ├── models.py                 # 9 张数据表定义（UUID 主键）
│       ├── views.py                  # 全部 API 视图函数
│       ├── core_business/
│       │   ├── ali_llm.py            # LangChain + ChromaDB RAG 对话引擎
│       │   ├── aliyun_speech.py      # 阿里云 TTS/ASR 语音服务封装
│       │   ├── user_talk_info.py     # 问诊问题库（晕眩7问+头痛11问）
│       │   └── train_data.txt        # 医疗知识训练数据（向量化来源）
│       ├── midware/
│       │   └── mid.py                # JWT 认证中间件
│       ├── tools/
│       │   ├── encrypt.py            # MD5 + Salt 密码加密
│       │   ├── tokenjwt.py           # JWT 签发与验证
│       │   └── formdetection.py      # Django ModelForm 表单校验
│       ├── oss/
│       │   ├── ossAli.py             # 阿里云 OSS Base64 图片上传
│       │   ├── oss_send_pdf.py       # PDF 文件上传至 OSS
│       │   ├── oss_send_word.py      # Word 文件上传至 OSS
│       │   └── ali_delete_file.py    # OSS 文件删除
│       ├── user_word_pdf/
│       │   ├── make_talk_pdf.py      # ReportLab 生成医疗 PDF 病历
│       │   └── make_word_form.py     # python-docx 填充 Word 问卷
│       └── reslut_template/          # 文档模板与输出目录
│           ├── template/             # Word 模板
│           └── result/               # 生成的文档
│
├── DizzyBot-frontend/                # Vue 3 前端
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js                # Vite 构建配置 + API 代理
│   ├── public/
│   │   └── haru_greeter_pro_jp/      # Live2D Haru 模型资源
│   │       └── runtime/
│   │           ├── haru_greeter_t05.model3.json
│   │           ├── haru_greeter_t05.moc3
│   │           ├── haru_greeter_t05.2048/  # 纹理贴图
│   │           └── motion/                # 26 个动作文件
│   └── src/
│       ├── main.js                   # 应用入口（Pinia + Router + TDesign）
│       ├── App.vue                   # 根组件
│       ├── router/index.js           # 路由表 + 导航守卫
│       ├── stores/token.js           # Pinia Token 持久化
│       ├── api/                      # API 服务层
│       │   ├── user/
│       │   │   ├── login.js          # 登录/注册
│       │   │   ├── user.js           # 用户信息
│       │   │   ├── chat.js           # AI 对话
│       │   │   ├── tts.js            # 语音合成
│       │   │   ├── registration.js   # 挂号预约
│       │   │   └── file.js           # 文件管理
│       │   └── admin/admin.js        # 医生端 API
│       ├── utils/
│       │   ├── request.js            # Axios 实例 + 拦截器
│       │   ├── audioRecorder.js      # 音频录制 + VAD + WAV 转换
│       │   └── alitts.js             # 前端 TTS 工具
│       ├── components/
│       │   ├── login/
│       │   │   ├── Live2D-home.vue   # Live2D 虚拟助手
│       │   │   ├── LoginForm.vue     # 登录表单
│       │   │   ├── RegisterForm.vue  # 注册表单
│       │   │   └── BrandHeader.vue   # 品牌头部
│       │   ├── CircularMenu.vue      # 环形功能菜单
│       │   ├── AiAvatar.vue          # AI 头像组件
│       │   ├── UserProfileModal.vue  # 用户资料模态框
│       │   └── file/FilePreview.vue  # PDF 文件预览
│       ├── views/
│       │   ├── login/index.vue       # 登录页
│       │   ├── register/index.vue    # 注册页
│       │   ├── home/index.vue        # 首页
│       │   ├── question/index.vue    # 智能问诊页
│       │   ├── form/index.vue        # 症状问卷页
│       │   ├── file/index.vue        # 文件管理页
│       │   ├── registration/index.vue# 挂号预约页
│       │   ├── admin/                # 医生端页面
│       │   └── 404/index.vue         # 404 页面
│       └── assets/
│           ├── icon/                 # 图标资源
│           └── style/                # 全局 CSS（7 个样式文件）
│
└── README.md
```

---

## API 接口一览

### 用户认证

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/user/register/` | 用户注册（手机号+密码，ModelForm 校验） |
| POST | `/user/login/` | 用户登录（返回 JWT Token） |
| POST | `/user/logout/` | 用户登出（Token 加入黑名单） |

### 用户信息

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/user/home/get_all_user_info/` | 获取用户完整信息 |
| POST | `/user/complete_user_info/` | 完善个人信息（姓名/年龄/性别/地址/身份证） |
| POST | `/user/upload_image/` | 上传头像（Base64 → OSS） |
| POST | `/user/change_address/` | 修改地址 |
| POST | `/user/change_age/` | 修改年龄 |

### AI 问诊

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/user/ali_llm_talk_to_user/` | AI 对话（LangChain RAG，支持多轮） |
| POST | `/user/tts/` | 文本转语音（返回 WAV 音频流） |
| POST | `/user/asr/` | 语音转文本（上传 WAV 音频） |
| GET | `/user/user_talk_question_answer/` | 获取晕眩问诊问题列表 |
| GET | `/user/user_form_question_answer/` | 获取头痛问卷问题列表 |
| POST | `/user/user_submit_talk_question/` | 提交问诊回答，生成 PDF 病历 |
| POST | `/user/user_form_question/` | 提交问卷回答，生成 Word 文档 |

### 文件管理

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/user/warehouse/get_user_pdf_url/` | 获取用户 PDF 文件列表 |
| GET | `/user/warehouse/get_user_word_url/` | 获取用户 Word 文件列表 |
| POST | `/user/delete_user_pdf_file/` | 删除 PDF 文件（OSS + 数据库） |
| POST | `/user/delete_user_word_file/` | 删除 Word 文件（OSS + 数据库） |

### 挂号预约

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/user_to_doctor/check_all_doctors_registrations/` | 查看所有医生及挂号状态 |
| POST | `/user_to_doctor/user_submit_registration/` | 提交挂号（扣减号源） |
| POST | `/user_to_doctor/user_cancel_registration/` | 取消挂号（归还号源） |

### 医生端

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/doctor/register/` | 医生注册 |
| POST | `/doctor/login/` | 医生登录 |
| POST | `/doctor/complete_doctor_info/` | 完善医生信息 |
| POST | `/doctor/upload_image/` | 上传医生头像 |
| GET | `/doctor/get_all_doctor_info/` | 获取医生信息 |
| POST | `/doctor/doctor_logout/` | 医生登出 |
| GET | `/user_to_doctor/doctor_check_all_have_registrations_users/` | 查看已挂号患者 |
| POST | `/user_to_doctor/doctor_set_registration_number/` | 设置挂号数量 |
| POST | `/user_to_doctor/doctor_check_user_pdf_info/` | 查看患者 PDF 病历 |
| POST | `/user_to_doctor/doctor_check_user_word_info/` | 查看患者 Word 问卷 |
| POST | `/user_to_doctor/doctor_finish_registration/` | 结束问诊 |

---

## 认证与安全

### JWT 认证流程

```
                登录请求
                   │
          ┌────────▼────────┐
          │  验证手机号/密码  │
          │  (MD5+Salt 比对) │
          └────────┬────────┘
                   │
          ┌────────▼────────┐
          │  签发 JWT Token  │  HS256 算法，7 天有效期
          │  (payload: id)   │
          └────────┬────────┘
                   │
          ┌────────▼────────┐
          │  前端 Pinia 存储  │  pinia-plugin-persistedstate 持久化到 localStorage
          └────────┬────────┘
                   │
          ┌────────▼────────┐
          │ Axios 拦截器自动  │  Authorization: Bearer <token>
          │ 附加到每个请求     │
          └────────┬────────┘
                   │
          ┌────────▼────────────┐
          │ Django 中间件全局校验 │  1. 解析 Bearer Token
          │ JWTAuthMiddleware   │  2. 验证签名 + 过期时间
          │                     │  3. 检查用户是否存在
          │                     │  4. 检查 Token 是否在黑名单
          └─────────────────────┘
```

### 安全机制

- **密码加密**：MD5 + Salt 哈希存储，盐值随机生成
- **注册校验**：Django ModelForm 实现手机号格式验证（正则 `^1[3-9]\d{9}$`）、密码强度校验（大小写+数字+特殊字符，8-12 位）、确认密码一致性
- **Token 黑名单**：用户登出时将 Token 写入 `Blacklist` 表，中间件每次请求校验黑名单
- **CORS 跨域**：`django-cors-headers` 配置跨域资源共享
- **前端路由守卫**：`router.beforeEach` 检查 Token 存在性，未认证自动跳转登录页
- **401 统一处理**：Axios 响应拦截器捕获 401 状态码，自动清除 Token 并跳转登录

---

## 数据模型

```
┌──────────────┐       ┌──────────────┐
│   UserInfo   │ 1──1  │  UserImage   │
│──────────────│       │──────────────│
│ user_id (PK) │       │ image_id (PK)│
│ username     │       │ user_id (FK) │
│ password     │       │ image_url    │
│ phone        │       │ status       │
│ age/gender   │       └──────────────┘
│ address      │
│ idnumber     │       ┌───────────────────┐
│ status       │ 1──N  │ UserTalkAIHistory │
└──────┬───────┘       │───────────────────│
       │               │ talk_history_id   │
       │               │ user_id (FK)      │
       │               │ talk_history_records│ (JSON)
       │               └───────────────────┘
       │
       │               ┌──────────────────────┐
       │ 1──N          │  UserAllPDFAndHistory │
       │               │──────────────────────│
       │               │ user_pdf_store_id    │
       │               │ user_id (FK)         │
       │               │ pdf_file_url         │
       │               │ talk_history_records  │ (JSON)
       │               └──────────────────────┘
       │
       │               ┌──────────────┐
       │ 1──N          │ UserWordInfo │
       │               │──────────────│
       │               │ user_word_id │
       │               │ user_id (FK) │
       │               │ word_url     │
       │               └──────────────┘
       │
       │   N──N        ┌──────────────┐
       ├──────────────▶│ UserToDoctor │◀──────────────┐
       │               │──────────────│               │
       │               │ user_doctor_id│              │
       │               │ user_id (FK) │   ┌──────────────┐
       │               │ doctor_id(FK)│   │ DoctorInfo   │
       │               └──────────────┘   │──────────────│
       │                                  │ doctor_id(PK)│
       │                                  │ username     │
       │                                  │ phone/password│
       │                                  │ registrations│ ← 剩余号源
       │                                  │ status       │
       │                                  └──────┬───────┘
       │                                         │ 1──1
       │                                  ┌──────▼───────┐
       │                                  │ DoctorImage  │
       │                                  │──────────────│
       │                                  │ image_id (PK)│
       │                                  │ doctor_id(FK)│
       │                                  │ image_url    │
       │                                  └──────────────┘

┌──────────────┐
│  Blacklist   │     JWT Token 黑名单（登出后失效）
│──────────────│
│ token (PK)   │
│ create_time  │
└──────────────┘
```

---

## 快速开始

### 环境要求

| 依赖 | 版本 |
|------|------|
| Node.js | >= 18.0 |
| npm | >= 8.0 |
| Python | >= 3.10 |
| MySQL | >= 5.7 |

### 后端启动

```bash
cd DizzyBot-Backend

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 安装依赖
pip install django django-cors-headers pyjwt requests oss2
pip install langchain langchain-openai langchain-community
pip install chromadb openai reportlab python-docx Pillow

# 配置数据库（修改 my_new_com/settings.py 中的 MySQL 连接信息）
# 创建数据库
mysql -u root -p -e "CREATE DATABASE my_new_com CHARACTER SET utf8mb4;"

# 执行迁移
python manage.py migrate

# 配置环境变量
# 设置以下环境变量：
#   ALI_API_KEY          - 阿里云 DashScope API Key
#   ALI_MODEL_PATH       - 模型名称 (如 qwen-turbo)
#   OSS_ACCESS_KEY_ID    - 阿里云 OSS AccessKey ID
#   OSS_ACCESS_KEY_SECRET- 阿里云 OSS AccessKey Secret
#   OSS_ENDPOINT         - OSS Endpoint
#   OSS_BUCKET_NAME      - OSS Bucket 名称
#   OSS_DOMAIN           - OSS 自定义域名

# 启动服务
python manage.py runserver 0.0.0.0:8000
```

### 前端启动

```bash
cd DizzyBot-frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
# 访问 http://localhost:5173
```

### 生产构建

```bash
cd DizzyBot-frontend
npm run build    # 输出到 dist/ 目录
```

---

## 页面导航

| 路径 | 页面 | 说明 |
|------|------|------|
| `/login` | 登录页 | 手机号 + 密码登录 |
| `/register` | 注册页 | 新用户注册 |
| `/home` | 首页 | 功能入口 + Live2D 虚拟助手 |
| `/question` | 智能问诊 | AI 对话 + 语音交互 |
| `/form` | 症状问卷 | 头痛 11 问结构化问卷 |
| `/file` | 文件管理 | 查看/下载/删除病历文档 |
| `/registration` | 挂号预约 | 浏览医生 + 在线挂号 |
| `/admin/login` | 医生登录 | 医生端独立登录 |
| `/admin` | 医生后台 | 患者管理 + 病历查阅 |

---

## 代码规模

| 指标 | 数量 |
|------|------|
| 前端源码 | ~3,000 行 (Vue/JS/TS/CSS) |
| 后端源码 | ~2,500 行 (Python) |
| 总代码量 | ~7,000+ 行 |
| 页面数量 | 12 个 |
| API 端点 | 25+ 个 |
| 数据表 | 9 张 |
| 前端组件 | 15+ 个 |
| Live2D 动作 | 26 个 |

---

## 许可证

本项目仅供学习交流使用。

---

<div align="center">

**DizzyBot** — 让智能医疗触手可及

</div>
