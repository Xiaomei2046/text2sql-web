import pandas as pd
import re
from sqlalchemy.orm import Session
from app.models import FitnessRecord
from app.database import SessionLocal, init_db


def parse_float(value):
    """安全地转换为浮点数"""
    if pd.isna(value) or value == "" or value is None:
        return None
    try:
        # 处理类似 "60(免体)" 的情况
        if isinstance(value, str):
            # 提取数字部分
            match = re.search(r'[-+]?[0-9]*\.?[0-9]+', value)
            if match:
                return float(match.group())
            return None
        return float(value)
    except:
        return None


def parse_int(value):
    """安全地转换为整数"""
    if pd.isna(value) or value == "" or value is None:
        return None
    try:
        if isinstance(value, str):
            match = re.search(r'[-+]?[0-9]+', value)
            if match:
                return int(match.group())
            return None
        return int(float(value))
    except:
        return None


def import_excel_data(excel_path: str, db: Session):
    """导入Excel数据到数据库"""
    df = pd.read_excel(excel_path)

    print(f"读取到 {len(df)} 条记录")
    print(f"列名: {df.columns.tolist()}")

    # 清空现有数据
    db.query(FitnessRecord).delete()

    records = []
    for _, row in df.iterrows():
        record = FitnessRecord(
            name=str(row.get("姓名", "")) if pd.notna(row.get("姓名")) else None,
            grade=str(row.get("年级", "")) if pd.notna(row.get("年级")) else None,
            gender=str(row.get("性别", "")) if pd.notna(row.get("性别")) else None,
            total_score=parse_float(row.get("综合成绩")),
            total_level=str(row.get("综合评定", "")) if pd.notna(row.get("综合评定")) else None,
            test_score=parse_float(row.get("测试成绩")),
            test_level=str(row.get("测试成绩评定", "")) if pd.notna(row.get("测试成绩评定")) else None,
            bonus_score=parse_float(row.get("附加分")),
            height_score=parse_float(row.get("身高成绩")),
            weight_score=parse_float(row.get("体重成绩")),
            bmi=parse_float(row.get("身高体重指数")),
            bmi_score=parse_float(row.get("身高体重成绩")),
            bmi_level=str(row.get("身高体重等级", "")) if pd.notna(row.get("身高体重等级")) else None,
            vital_capacity=parse_float(row.get("肺活量成绩")),
            vital_capacity_score=parse_float(row.get("肺活量得分")),
            vital_capacity_level=str(row.get("肺活量等级", "")) if pd.notna(row.get("肺活量等级")) else None,
            run_50m=parse_float(row.get("50米跑成绩")),
            run_50m_score=parse_float(row.get("50米跑得分")),
            run_50m_level=str(row.get("50米跑等级", "")) if pd.notna(row.get("50米跑等级")) else None,
            sit_reach=parse_float(row.get("坐位体前屈成绩")),
            sit_reach_score=parse_float(row.get("坐位体前屈得分")),
            sit_reach_level=str(row.get("坐位体前屈等级", "")) if pd.notna(row.get("坐位体前屈等级")) else None,
            standing_jump=parse_float(row.get("立定跳远成绩")),
            standing_jump_score=parse_float(row.get("立定跳远得分")),
            standing_jump_level=str(row.get("立定跳远等级", "")) if pd.notna(row.get("立定跳远等级")) else None,
            run_1000m=str(row.get("1000米跑成绩", "")) if pd.notna(row.get("1000米跑成绩")) else None,
            run_1000m_score=parse_float(row.get("1000米跑得分")),
            run_1000m_level=str(row.get("1000米跑等级", "")) if pd.notna(row.get("1000米跑等级")) else None,
            pull_up=parse_int(row.get("引体向上成绩")),
            pull_up_score=parse_float(row.get("引体向上得分")),
            pull_up_level=str(row.get("引体向上等级", "")) if pd.notna(row.get("引体向上等级")) else None,
        )
        records.append(record)

    db.add_all(records)
    db.commit()
    print(f"成功导入 {len(records)} 条记录")


if __name__ == "__main__":
    # 初始化数据库
    init_db()

    # 导入数据
    db = SessionLocal()
    try:
        import_excel_data("/Users/xiaomeili/demo_projects/sql-web/初一男.xlsx", db)
    finally:
        db.close()
