# 生活记账工具

一个基于 Python Flask + Vue 3 的在线生活记账工具，支持移动端显示。

## 功能特性

### 1. 记账功能
- 支持添加收入/支出记录
- 金额输入支持小数点后两位
- 分类选择（默认分类 + 自定义分类）
- 事项备注
- 时间自动填充（支持校准服务器时间）
- 自定义分类添加/删除

### 2. 月度计划
- 设置每月预算
- 预算进度可视化
- 超出预算时记账提示
- 剩余预算不足时提醒
- 分类统计

### 3. 转盘小工具
- "今天吃什么"转盘抽奖
- 默认选项：火锅、烧烤、日料、中餐、西餐、快餐、麻辣烫、奶茶
- 支持自定义添加/删除选项
- 流畅的旋转动画（使用 easeOutCubic 缓动函数，缓缓停下）
- 结果弹窗展示

### 4. UI 设计
- 渐变色彩设计
- 卡片式布局
- 移动端优先设计
- 底部导航栏
- 响应式布局

## 技术栈

### 后端
- Python 3.8+
- Flask 3.0
- Flask-SQLAlchemy（ORM）
- Flask-JWT-Extended（JWT 认证）
- Flask-CORS（跨域支持）
- SQLite 数据库

### 前端
- Vue 3
- Vite
- Vue Router 4
- Pinia（状态管理）
- Axios（HTTP 请求）
- Vant UI（移动端 UI 组件库）
- Less（CSS 预处理器）

## 项目结构

```
bills/
├── backend/                    # 后端代码
│   ├── routes/                # API 路由
│   │   ├── __init__.py
│   │   ├── auth.py            # 用户认证
│   │   ├── bills.py           # 账单管理
│   │   ├── categories.py      # 分类管理
│   │   ├── plans.py           # 计划管理
│   │   └── time.py            # 时间同步
│   ├── app.py                 # Flask 应用入口
│   ├── config.py              # 配置文件
│   ├── extensions.py          # 扩展初始化（db, jwt）
│   ├── models.py               # 数据库模型
│   └── requirements.txt        # Python 依赖
├── frontend/                   # 前端代码
│   ├── src/
│   │   ├── router/             # 路由配置
│   │   ├── services/           # API 服务
│   │   ├── stores/             # 状态管理
│   │   ├── styles/             # 样式文件
│   │   ├── views/              # 页面组件
│   │   ├── App.vue
│   │   └── main.js
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## 安装与运行

### 后端安装

1. 进入后端目录：
```bash
cd backend
```

2. 创建虚拟环境（推荐）：
```bash
python -m venv venv
```

3. 激活虚拟环境：
```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

4. 安装依赖：
```bash
pip install -r requirements.txt
```

5. 运行后端服务器：
```bash
python app.py
```

后端服务器将在 `http://localhost:5000` 启动。

### 前端安装

1. 进入前端目录：
```bash
cd frontend
```

2. 安装依赖：
```bash
npm install
```

3. 运行开发服务器：
```bash
npm run dev
```

前端开发服务器将在 `http://localhost:3000` 启动。

### 访问应用

在浏览器中打开 `http://localhost:3000` 即可使用应用。

## API 接口

### 认证接口
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/profile` - 获取用户信息（需要认证）

### 账单接口
- `GET /api/bills` - 获取账单列表
- `GET /api/bills/stats` - 获取月度统计
- `POST /api/bills` - 添加账单
- `DELETE /api/bills/<id>` - 删除账单

### 计划接口
- `GET /api/plans` - 获取月度计划
- `POST /api/plans` - 设置月度计划
- `GET /api/plans/check-budget` - 检查预算状态

### 分类接口
- `GET /api/categories` - 获取分类列表
- `POST /api/categories` - 添加自定义分类
- `DELETE /api/categories/<id>` - 删除自定义分类

### 时间接口
- `GET /api/time/sync` - 同步服务器时间
- `GET /api/time/current` - 获取当前时间

## 使用说明

### 1. 注册/登录
- 首次使用需要注册账户
- 登录后自动同步服务器时间

### 2. 记账
- 选择收入/支出类型
- 输入金额（支持小数）
- 选择分类（可添加自定义分类）
- 填写事项备注（可选）
- 确认时间（可校准服务器时间）
- 点击保存

### 3. 设置月度计划
- 进入"我的"页面
- 点击"月度计划"
- 选择月份
- 输入预算金额
- 保存计划

### 4. 使用转盘
- 进入"转盘"页面
- 可添加/删除自定义选项
- 点击"开始抽奖"
- 转盘旋转后显示结果

## 开发说明

### 后端
- 数据库使用 SQLite，首次运行自动创建
- JWT Token 有效期为 7 天
- 密码使用 Werkzeug 进行哈希存储

### 前端
- 使用 Vant UI 组件库
- 使用 Pinia 进行状态管理
- 转盘动画使用 requestAnimationFrame 实现流畅动画
- 缓动函数：easeOutCubic 实现缓缓停下效果

## 移动端适配

- 响应式布局
- 底部导航栏
- 卡片式设计
- 触摸友好的输入
- 数字键盘支持

## 许可证

MIT License

"# bills_project-_i" 
