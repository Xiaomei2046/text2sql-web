# 🏃 体测数据智能问答系统

基于 LLM 的体测数据智能查询和问答系统，支持自然语言转 SQL 查询和智能问答功能。

![web界面](./interface.png)
## ✨ 功能特性

- **🔍 智能问数 (NL2SQL)**：用自然语言查询体测数据，AI 自动生成 SQL
- **💬 智能问答 (RAG)**：基于体测数据的智能问答和建议
- **📊 数据可视化**：实时统计图表展示
- **🤖 多模型支持**：支持 OpenAI、DeepSeek、通义千问、Ollama 等

## 🛠️ 技术栈

### 前端
- Vue 3 + TypeScript + Vite
- Naive UI (组件库)
- ECharts (图表)
- Pinia (状态管理)

### 后端
- FastAPI (Web框架)
- SQLAlchemy (ORM)
- PostgreSQL/SQLite (数据库)
- LangChain + LangGraph (LLM框架)

## 🚀 快速开始

### 1. 安装依赖

```bash
# 后端依赖
cd backend
source venv/bin/activate
pip install -r requirements.txt

# 前端依赖
cd ../frontend
npm install
```

### 2. 配置环境变量

编辑 `backend/.env` 文件：

```bash
# 选择LLM提供商 (openai/deepseek/qwen/ollama)
LLM_PROVIDER=openai

# OpenAI API Key (如果使用OpenAI)
OPENAI_API_KEY=your_api_key_here

# 或者使用Ollama本地模型（无需API Key）
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
```

### 3. 启动服务

**方式一：分别启动**

```bash
# 终端1：启动后端
cd backend
source venv/bin/activate
python run.py

# 终端2：启动前端
cd frontend
npm run dev
```

**方式二：一键启动（需要配置）**

```bash
# 安装 concurrently
npm install -g concurrently

# 在项目根目录运行
npm run dev:all
```

### 4. 访问应用

- 前端界面：http://localhost:5173
- API文档：http://localhost:8000/docs

## 📖 使用示例

### 问数功能示例

- "引体向上不及格的有多少人？"
- "1000米跑成绩前10名是谁？"
- "各综合评定等级的人数分布"
- "立定跳远平均分是多少？"

### 问答功能示例

- "如何提高立定跳远成绩？"
- "引体向上训练建议"
- "初一男生体测标准是什么？"

## 🗂️ 项目结构

```
sql-web/
├── backend/              # 后端代码
│   ├── app/
│   │   ├── main.py       # FastAPI主应用
│   │   ├── models.py     # 数据库模型
│   │   ├── database.py   # 数据库配置
│   │   ├── llm_service.py # LLM服务
│   │   └── import_data.py # 数据导入
│   ├── venv/             # Python虚拟环境
│   ├── .env              # 环境变量
│   └── run.py            # 启动脚本
├── frontend/             # 前端代码
│   ├── src/
│   │   ├── components/   # 组件
│   │   ├── stores/       # Pinia状态管理
│   │   ├── views/        # 页面视图
│   │   └── App.vue       # 根组件
│   └── package.json
└── 初一男.xlsx           # 体测数据
```

## 🔧 配置说明

### LLM 提供商配置

| 提供商 | 配置项 | 说明 |
|--------|--------|------|
| OpenAI | `OPENAI_API_KEY` | 需要API Key |
| DeepSeek | `DEEPSEEK_API_KEY` | 需要API Key |
| 通义千问 | `QWEN_API_KEY` | 需要API Key |
| Ollama | `OLLAMA_BASE_URL` | 本地运行，无需API Key |

### 数据库配置

默认使用 SQLite（无需额外安装）：
```bash
DATABASE_URL=sqlite:///./fitness.db
```

也可以使用 PostgreSQL：
```bash
DATABASE_URL=postgresql://user:password@localhost:5432/fitness_db
```

## 📝 数据说明

当前数据集包含初一男生体测数据，共247条记录，31个字段：

- **基本信息**：姓名、年级、性别
- **综合评定**：综合成绩、综合评定、测试成绩、附加分
- **身高体重**：身高、体重、BMI指数及等级
- **肺活量**：肺活量成绩、得分、等级
- **50米跑**：成绩、得分、等级
- **坐位体前屈**：成绩、得分、等级
- **立定跳远**：成绩、得分、等级
- **1000米跑**：成绩、得分、等级
- **引体向上**：成绩、得分、等级

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License
