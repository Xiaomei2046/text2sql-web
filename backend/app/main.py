from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text, func
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
import os
from dotenv import load_dotenv

from app.database import get_db, init_db
from app.models import FitnessRecord
from app.llm_service import llm_service

load_dotenv()

app = FastAPI(
    title="体测数据智能问答系统",
    description="基于LLM的体测数据查询和问答系统",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic模型
class QueryRequest(BaseModel):
    question: str
    provider: Optional[str] = None


class QueryResponse(BaseModel):
    question: str
    sql: Optional[str] = None
    data: Optional[List[Dict]] = None
    explanation: Optional[str] = None
    error: Optional[str] = None


class ChatRequest(BaseModel):
    question: str
    provider: Optional[str] = None


class ChatResponse(BaseModel):
    question: str
    answer: str


class StatsResponse(BaseModel):
    total_count: int
    level_distribution: Dict[str, int]
    avg_scores: Dict[str, float]


@app.on_event("startup")
async def startup_event():
    """启动时初始化数据库"""
    init_db()


@app.get("/")
async def root():
    return {"message": "体测数据智能问答系统 API", "version": "1.0.0"}


@app.post("/api/query", response_model=QueryResponse)
async def query_data(request: QueryRequest, db: Session = Depends(get_db)):
    """
    自然语言查询数据（NL2SQL）
    """
    try:
        # 如果指定了provider，临时切换
        if request.provider:
            llm_service.set_provider(request.provider)

        # 生成SQL
        result = llm_service.nl2sql(request.question)

        if "error" in result:
            return QueryResponse(
                question=request.question,
                error=result["error"]
            )

        sql = result.get("sql", "")
        explanation = result.get("explanation", "")

        # 执行SQL
        if sql:
            # 安全检查：只允许SELECT语句
            if not sql.strip().upper().startswith("SELECT"):
                return QueryResponse(
                    question=request.question,
                    sql=sql,
                    error="只允许执行SELECT查询语句"
                )

            try:
                result_proxy = db.execute(text(sql))
                rows = result_proxy.fetchall()
                columns = result_proxy.keys()

                # 转换为字典列表
                data = []
                for row in rows:
                    data.append({col: val for col, val in zip(columns, row)})

                return QueryResponse(
                    question=request.question,
                    sql=sql,
                    data=data,
                    explanation=explanation
                )
            except Exception as e:
                return QueryResponse(
                    question=request.question,
                    sql=sql,
                    error=f"SQL执行错误: {str(e)}"
                )

        return QueryResponse(
            question=request.question,
            error="无法生成SQL语句"
        )

    except Exception as e:
        return QueryResponse(
            question=request.question,
            error=f"处理错误: {str(e)}"
        )


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    智能问答
    """
    try:
        # 如果指定了provider，临时切换
        if request.provider:
            llm_service.set_provider(request.provider)

        # 获取一些统计数据作为上下文
        stats = get_stats_data(db)
        context = f"""
当前数据集统计：
- 总人数: {stats['total_count']}
- 综合评定分布: {stats['level_distribution']}
- 平均分: {stats['avg_scores']}
"""

        # 调用LLM
        answer = llm_service.chat(request.question, context)

        return ChatResponse(
            question=request.question,
            answer=answer
        )

    except Exception as e:
        return ChatResponse(
            question=request.question,
            answer=f"抱歉，处理您的问题时出现错误: {str(e)}"
        )


@app.get("/api/stats", response_model=StatsResponse)
async def get_stats(db: Session = Depends(get_db)):
    """
    获取统计数据
    """
    return get_stats_data(db)


def get_stats_data(db: Session) -> Dict[str, Any]:
    """获取统计数据"""
    # 总人数
    total_count = db.query(FitnessRecord).count()

    # 综合评定分布
    level_distribution = {}
    levels = db.query(FitnessRecord.total_level).distinct().all()
    for level in levels:
        if level[0]:
            count = db.query(FitnessRecord).filter(
                FitnessRecord.total_level == level[0]
            ).count()
            level_distribution[level[0]] = count

    # 平均分
    avg_scores = {}
    avg_result = db.query(
        func.avg(FitnessRecord.total_score).label("avg_total"),
        func.avg(FitnessRecord.bmi_score).label("avg_bmi"),
        func.avg(FitnessRecord.vital_capacity_score).label("avg_vc"),
        func.avg(FitnessRecord.run_50m_score).label("avg_50m"),
        func.avg(FitnessRecord.sit_reach_score).label("avg_sit"),
        func.avg(FitnessRecord.standing_jump_score).label("avg_jump"),
        func.avg(FitnessRecord.run_1000m_score).label("avg_1000m"),
        func.avg(FitnessRecord.pull_up_score).label("avg_pull"),
    ).first()

    if avg_result:
        avg_scores = {
            "total": round(avg_result[0] or 0, 2),
            "bmi": round(avg_result[1] or 0, 2),
            "vital_capacity": round(avg_result[2] or 0, 2),
            "run_50m": round(avg_result[3] or 0, 2),
            "sit_reach": round(avg_result[4] or 0, 2),
            "standing_jump": round(avg_result[5] or 0, 2),
            "run_1000m": round(avg_result[6] or 0, 2),
            "pull_up": round(avg_result[7] or 0, 2),
        }

    return {
        "total_count": total_count,
        "level_distribution": level_distribution,
        "avg_scores": avg_scores
    }


@app.get("/api/records")
async def get_records(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    获取记录列表
    """
    records = db.query(FitnessRecord).offset(skip).limit(limit).all()
    return records


@app.get("/api/providers")
async def get_providers():
    """
    获取支持的LLM提供商列表
    """
    return {
        "providers": [
            {"id": "openai", "name": "OpenAI", "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini")},
            {"id": "deepseek", "name": "DeepSeek", "model": os.getenv("DEEPSEEK_MODEL", "deepseek-chat")},
            {"id": "qwen", "name": "通义千问", "model": os.getenv("QWEN_MODEL", "qwen-turbo")},
            {"id": "ollama", "name": "Ollama (本地)", "model": os.getenv("OLLAMA_MODEL", "qwen2.5")},
        ],
        "current": llm_service.current_provider
    }


@app.post("/api/providers/{provider}")
async def set_provider(provider: str):
    """
    设置当前LLM提供商
    """
    try:
        llm_service.set_provider(provider)
        return {"success": True, "provider": provider}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
