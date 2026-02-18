#!/usr/bin/env python3
"""
启动脚本：初始化数据库并导入数据，然后启动服务
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import init_db
from app.import_data import import_excel_data, SessionLocal


def main():
    print("🚀 正在初始化体测数据智能问答系统...")

    # 初始化数据库表
    print("📦 正在创建数据库表...")
    init_db()

    # 导入Excel数据
    print("📊 正在导入体测数据...")
    db = SessionLocal()
    try:
        excel_path = "/Users/xiaomeili/demo_projects/sql-web/初一男.xlsx"
        import_excel_data(excel_path, db)
        print("✅ 数据导入成功！")
    except Exception as e:
        print(f"⚠️ 数据导入失败: {e}")
        print("如果数据库已有数据，将继续使用现有数据")
    finally:
        db.close()

    # 启动服务
    print("🌐 正在启动API服务...")
    print("服务地址: http://localhost:8000")
    print("API文档: http://localhost:8000/docs")
    print("\n按 Ctrl+C 停止服务\n")

    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()
