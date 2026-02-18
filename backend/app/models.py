from sqlalchemy import Column, Integer, String, Float, DateTime, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class FitnessRecord(Base):
    """体测数据模型"""
    __tablename__ = "fitness_records"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), comment="姓名")
    grade = Column(String(20), comment="年级")
    gender = Column(String(10), comment="性别")

    # 综合评定
    total_score = Column(Float, comment="综合成绩")
    total_level = Column(String(20), comment="综合评定")
    test_score = Column(Float, comment="测试成绩")
    test_level = Column(String(20), comment="测试成绩评定")
    bonus_score = Column(Float, comment="附加分")

    # 身高体重
    height_score = Column(Float, comment="身高成绩")
    weight_score = Column(Float, comment="体重成绩")
    bmi = Column(Float, comment="身高体重指数")
    bmi_score = Column(Float, comment="身高体重成绩")
    bmi_level = Column(String(20), comment="身高体重等级")

    # 肺活量
    vital_capacity = Column(Float, comment="肺活量成绩")
    vital_capacity_score = Column(Float, comment="肺活量得分")
    vital_capacity_level = Column(String(20), comment="肺活量等级")

    # 50米跑
    run_50m = Column(Float, comment="50米跑成绩")
    run_50m_score = Column(Float, comment="50米跑得分")
    run_50m_level = Column(String(20), comment="50米跑等级")

    # 坐位体前屈
    sit_reach = Column(Float, comment="坐位体前屈成绩")
    sit_reach_score = Column(Float, comment="坐位体前屈得分")
    sit_reach_level = Column(String(20), comment="坐位体前屈等级")

    # 立定跳远
    standing_jump = Column(Float, comment="立定跳远成绩")
    standing_jump_score = Column(Float, comment="立定跳远得分")
    standing_jump_level = Column(String(20), comment="立定跳远等级")

    # 1000米跑
    run_1000m = Column(String(10), comment="1000米跑成绩")
    run_1000m_score = Column(Float, comment="1000米跑得分")
    run_1000m_level = Column(String(20), comment="1000米跑等级")

    # 引体向上
    pull_up = Column(Integer, comment="引体向上成绩")
    pull_up_score = Column(Float, comment="引体向上得分")
    pull_up_level = Column(String(20), comment="引体向上等级")

    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")


# 数据库表结构信息，用于NL2SQL
table_schema = """
表名: fitness_records (体测记录表)

字段说明:
- id: 主键ID
- name: 姓名
- grade: 年级
- gender: 性别
- total_score: 综合成绩 (数值)
- total_level: 综合评定 (优秀/良好/及格/不及格)
- test_score: 测试成绩 (数值)
- test_level: 测试成绩评定 (优秀/良好/及格/不及格)
- bonus_score: 附加分 (数值)
- height_score: 身高成绩 (数值,单位cm)
- weight_score: 体重成绩 (数值,单位kg)
- bmi: 身高体重指数 (数值)
- bmi_score: 身高体重成绩 (数值)
- bmi_level: 身高体重等级 (优秀/良好/及格/不及格)
- vital_capacity: 肺活量成绩 (数值,单位ml)
- vital_capacity_score: 肺活量得分 (数值)
- vital_capacity_level: 肺活量等级 (优秀/良好/及格/不及格)
- run_50m: 50米跑成绩 (数值,单位秒)
- run_50m_score: 50米跑得分 (数值)
- run_50m_level: 50米跑等级 (优秀/良好/及格/不及格)
- sit_reach: 坐位体前屈成绩 (数值,单位cm)
- sit_reach_score: 坐位体前屈得分 (数值)
- sit_reach_level: 坐位体前屈等级 (优秀/良好/及格/不及格)
- standing_jump: 立定跳远成绩 (数值,单位cm)
- standing_jump_score: 立定跳远得分 (数值)
- standing_jump_level: 立定跳远等级 (优秀/良好/及格/不及格)
- run_1000m: 1000米跑成绩 (字符串,格式如"4'30\"")
- run_1000m_score: 1000米跑得分 (数值)
- run_1000m_level: 1000米跑等级 (优秀/良好/及格/不及格)
- pull_up: 引体向上成绩 (整数,单位个)
- pull_up_score: 引体向上得分 (数值)
- pull_up_level: 引体向上等级 (优秀/良好/及格/不及格)
- created_at: 创建时间

等级说明: 优秀 >= 90分, 良好 80-89分, 及格 60-79分, 不及格 < 60分
"""
