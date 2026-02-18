import os
from typing import Dict, Any, Optional, List
from langchain_openai import ChatOpenAI
from langchain_community.chat_models import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import JsonOutputParser
from app.models import table_schema
from dotenv import load_dotenv

load_dotenv()


class LLMService:
    """LLM服务，支持多模型切换"""

    def __init__(self):
        self.current_provider = os.getenv("LLM_PROVIDER", "openai")
        self.llm = self._create_llm()

    def _create_llm(self):
        """创建LLM实例"""
        provider = self.current_provider.lower()

        if provider == "openai":
            return ChatOpenAI(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                temperature=0.1,
                api_key=os.getenv("OPENAI_API_KEY")
            )
        elif provider == "deepseek":
            return ChatOpenAI(
                model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
                temperature=0.1,
                api_key=os.getenv("DEEPSEEK_API_KEY"),
                base_url="https://api.deepseek.com"
            )
        elif provider == "qwen":
            return ChatOpenAI(
                model=os.getenv("QWEN_MODEL", "qwen-turbo"),
                temperature=0.1,
                api_key=os.getenv("QWEN_API_KEY"),
                base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
            )
        elif provider == "ollama":
            return ChatOllama(
                model=os.getenv("OLLAMA_MODEL", "qwen2.5"),
                temperature=0.1,
                base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            )
        else:
            raise ValueError(f"不支持的LLM提供商: {provider}")

    def set_provider(self, provider: str):
        """切换LLM提供商"""
        self.current_provider = provider
        self.llm = self._create_llm()

    def nl2sql(self, question: str) -> Dict[str, Any]:
        """自然语言转SQL"""
        system_prompt = f"""你是一个专业的SQL生成助手。根据用户的问题，生成PostgreSQL查询语句。

数据库表结构如下：
{table_schema}

要求：
1. 只返回JSON格式的结果，不要返回其他内容
2. SQL必须是有效的PostgreSQL语法
3. 对于中文内容，使用UTF-8编码
4. 返回格式：{{"sql": "生成的SQL", "explanation": "查询说明"}}
5. 如果无法生成SQL，返回：{{"error": "错误原因"}}

注意：
- 引体向上成绩字段是pull_up
- 1000米跑成绩字段是run_1000m
- 50米跑成绩字段是run_50m
- 等级字段包括：total_level, bmi_level, vital_capacity_level, run_50m_level, sit_reach_level, standing_jump_level, run_1000m_level, pull_up_level
"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=question)
        ]

        response = self.llm.invoke(messages)

        try:
            parser = JsonOutputParser()
            result = parser.parse(response.content)
            return result
        except Exception as e:
            # 如果解析失败，尝试提取SQL
            content = response.content
            return {
                "sql": self._extract_sql(content),
                "explanation": "从回答中提取的SQL"
            }

    def _extract_sql(self, content: str) -> str:
        """从文本中提取SQL语句"""
        # 尝试提取代码块中的SQL
        import re

        # 匹配 ```sql ... ``` 或 ``` ... ```
        patterns = [
            r'```sql\s*(.*?)\s*```',
            r'```\s*(.*?)\s*```',
            r'SELECT.*?;'
        ]

        for pattern in patterns:
            match = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
            if match:
                sql = match.group(1) if match.groups() else match.group(0)
                return sql.strip()

        return content.strip()

    def chat(self, question: str, context: Optional[str] = None) -> str:
        """智能问答"""
        system_prompt = """你是一个专业的体育测试数据分析师和体育健康顾问。

你可以帮助用户：
1. 分析体测数据，提供统计洞察
2. 回答关于体育测试标准的问题
3. 提供运动训练建议
4. 解释各项体测指标的含义

请用中文回答，保持专业、友好的语气。
"""

        if context:
            system_prompt += f"\n\n相关数据上下文：\n{context}"

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=question)
        ]

        response = self.llm.invoke(messages)
        return response.content


# 全局LLM服务实例
llm_service = LLMService()
