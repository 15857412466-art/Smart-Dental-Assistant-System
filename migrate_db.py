#!/usr/bin/env python3
"""
数据库迁移脚本
用于添加新的用户信息字段
运行: python migrate_db.py
"""
import sqlite3
import sys

def migrate_database():
    """迁移数据库，添加新字段"""
    try:
        conn = sqlite3.connect('dental.db')
        cursor = conn.cursor()
        
        print("=" * 50)
        print("开始数据库迁移...")
        print("=" * 50)
        
        # 1. 检查users表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        if not cursor.fetchone():
            print("❌ 错误：users表不存在！")
            print("✅ 将在首次运行应用时自动创建")
            conn.close()
            return True
        
        # 2. 获取现有字段
        cursor.execute("PRAGMA table_info(users)")
        columns = cursor.fetchall()
        column_names = [col[1] for col in columns]
        
        print(f"📋 现有字段 ({len(column_names)}个):")
        for i, col in enumerate(columns, 1):
            print(f"  {i}. {col[1]} ({col[2]}) {'⭐ 主键' if col[5] else ''}")
        
        # 3. 需要添加的字段
        new_columns = [
            ('name', 'TEXT', '姓名'),
            ('gender', 'TEXT', '性别'),
            ('birth_date', 'TEXT', '出生日期'),
            ('phone', 'TEXT', '手机号码'),
            ('email', 'TEXT', '电子邮箱'),
            ('age', 'INTEGER', '年龄'),
            ('has_history', 'TEXT', '口腔病史'),
            ('allergy', 'TEXT', '过敏史'),
            ('last_checkup', 'TEXT', '最后检查日期')
        ]
        
        added_count = 0
        for col_name, col_type, col_desc in new_columns:
            if col_name not in column_names:
                print(f"\n➕ 添加字段: {col_name} ({col_desc})")
                try:
                    cursor.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_type} DEFAULT ''")
                    print(f"   ✅ 成功添加字段 {col_name}")
                    added_count += 1
                except Exception as e:
                    print(f"   ❌ 添加失败: {e}")
            else:
                print(f"   ✅ 字段 {col_name} 已存在")
        
        # 4. 检查其他表是否存在，不存在则创建
        tables_to_check = ['reminders', 'search_history', 'dental_records']
        for table in tables_to_check:
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
            if not cursor.fetchone():
                print(f"\n📊 创建缺失的表: {table}")
                
                if table == 'reminders':
                    cursor.execute('''
                        CREATE TABLE reminders (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            user_id INTEGER,
                            reminder_type TEXT,
                            due_date TEXT,
                            message TEXT,
                            notified INTEGER DEFAULT 0,
                            FOREIGN KEY (user_id) REFERENCES users (id)
                        )
                    ''')
                elif table == 'search_history':
                    cursor.execute('''
                        CREATE TABLE search_history (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            user_id INTEGER,
                            symptom TEXT,
                            search_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            FOREIGN KEY (user_id) REFERENCES users (id)
                        )
                    ''')
                elif table == 'dental_records':
                    cursor.execute('''
                        CREATE TABLE dental_records (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            user_id INTEGER,
                            tooth_position TEXT,
                            problem_type TEXT,
                            diagnosis_date TEXT,
                            notes TEXT,
                            created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            FOREIGN KEY (user_id) REFERENCES users (id)
                        )
                    ''')
                print(f"   ✅ 表 {table} 创建成功")
        
        conn.commit()
        
        # 5. 显示最终表结构
        print("\n" + "=" * 50)
        print("📊 数据库完整结构:")
        print("=" * 50)
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = cursor.fetchall()
        
        for table_name, in tables:
            print(f"\n📁 表名: {table_name}")
            cursor.execute(f"PRAGMA table_info({table_name})")
            cols = cursor.fetchall()
            for col in cols:
                pk = "⭐ 主键" if col[5] else ""
                print(f"  - {col[1]} ({col[2]}) {pk}")
        
        conn.close()
        
        print("\n" + "=" * 50)
        if added_count > 0:
            print(f"🎉 数据库迁移完成！新增了 {added_count} 个字段")
        else:
            print("✅ 数据库已是最新版本，无需迁移")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"\n❌ 迁移失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    print("🦷 口腔智能助手 - 数据库迁移工具")
    print("📁 数据库文件: dental.db")
    
    # 检查数据库文件是否存在
    import os
    if not os.path.exists('dental.db'):
        print("⚠️  警告：数据库文件 dental.db 不存在")
        print("   将在首次运行 app.py 时自动创建")
        print("   是否要提前创建数据库? (y/n)")
        choice = input().strip().lower()
        if choice == 'y':
            from app import init_db
            init_db()
            print("✅ 数据库创建完成")
    
    if migrate_database():
        print("\n🎯 下一步操作:")
        print("  1. 重启 Flask 应用: python app.py")
        print("  2. 访问调试页面: http://localhost:5000/api/debug/db")
        print("  3. 注册新用户并测试功能")
    else:
        print("\n❌ 迁移失败，请检查错误信息")
        sys.exit(1)