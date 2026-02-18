#!/usr/bin/env python3
"""数据导入脚本"""
import sys
sys.path.insert(0, '/Users/xiaomeili/demo_projects/sql-web/backend')

from app.import_data import import_excel_data, SessionLocal

db = SessionLocal()
try:
    import_excel_data('/Users/xiaomeili/demo_projects/sql-web/初一男.xlsx', db)
    print('数据导入成功')
finally:
    db.close()
