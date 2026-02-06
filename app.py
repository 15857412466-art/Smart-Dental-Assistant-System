from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_from_directory
import json
import sqlite3
from datetime import datetime, timedelta
import hashlib
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = 'dental_assistant_secret_key_2024'  # 生产环境请修改
app.config['DATABASE'] = 'dental.db'

# 加载知识库
try:
    with open('knowledge.json', 'r', encoding='utf-8') as f:
        KNOWLEDGE = json.load(f)
except Exception as e:
    print(f"加载知识库失败: {e}")
    KNOWLEDGE = {
        "症状库": [],
        "科普知识": {},
        "护理计划": {},
        "常见问题": {},
        "饮食建议": {}
    }

# 数据库辅助函数
def get_db():
    """获取数据库连接"""
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """初始化数据库"""
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        
        # 用户表 - 包含完整字段（修复后的）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                name TEXT DEFAULT '',
                gender TEXT DEFAULT '',
                birth_date TEXT DEFAULT '',
                phone TEXT DEFAULT '',
                email TEXT DEFAULT '',
                age INTEGER DEFAULT 0,
                has_history TEXT DEFAULT '',
                allergy TEXT DEFAULT '',
                last_checkup TEXT DEFAULT '',
                create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 提醒表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                reminder_type TEXT,
                due_date TEXT,
                message TEXT,
                notified INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # 搜索记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                symptom TEXT,
                search_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # 牙齿记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS dental_records (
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
        
        db.commit()
        db.close()

def hash_password(password):
    """密码哈希"""
    return hashlib.sha256(password.encode()).hexdigest()

def login_required(f):
    """登录装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'success': False, 'message': '请先登录'}), 401
        return f(*args, **kwargs)
    return decorated_function

# 路由定义
@app.route('/')
def index():
    """主页"""
    if 'user_id' in session:
        return render_template('index.html', logged_in=True, username=session.get('username'))
    return render_template('index.html', logged_in=False)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """登录"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT id, password_hash FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        db.close()
        
        if user and user['password_hash'] == hash_password(password):
            session['user_id'] = user['id']
            session['username'] = username
            return jsonify({'success': True, 'redirect': url_for('index')})
        else:
            return jsonify({'success': False, 'message': '用户名或密码错误'})
    
    return render_template('index.html')

@app.route('/register', methods=['POST'])
def register():
    """注册"""
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')
    
    # 基本字段
    name = request.form.get('name', username)
    gender = request.form.get('gender', '')
    phone = request.form.get('phone', '')
    email = request.form.get('email', '')
    birth_date = request.form.get('birth_date', '')
    
    # 健康字段
    age_str = request.form.get('age', '0')
    age = int(age_str) if age_str.isdigit() else 0
    has_history = request.form.get('has_history', '')
    allergy = request.form.get('allergy', '')
    
    if not username or not password:
        return jsonify({'success': False, 'message': '用户名和密码不能为空'})
    
    if len(password) < 6:
        return jsonify({'success': False, 'message': '密码至少6位'})
    
    try:
        db = get_db()
        cursor = db.cursor()
        
        # 检查用户名是否已存在
        cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
        if cursor.fetchone():
            db.close()
            return jsonify({'success': False, 'message': '用户名已存在'})
        
        # 插入新用户
        cursor.execute('''
            INSERT INTO users (
                username, password_hash, name, gender, birth_date, 
                phone, email, age, has_history, allergy
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            username, hash_password(password), name, gender, birth_date,
            phone, email, age, has_history, allergy
        ))
        
        user_id = cursor.lastrowid
        
        # 为用户创建初始提醒
        if age > 0:
            if age < 12:
                reminder_types = ["儿童定期涂氟", "窝沟封闭检查", "每半年口腔检查"]
            elif age >= 60:
                reminder_types = ["老年人牙齿检查", "假牙清洁提醒", "口腔癌筛查"]
            else:
                reminder_types = ["洗牙提醒", "牙线使用提醒", "年度口腔检查"]
            
            for reminder in reminder_types:
                due_date = datetime.now() + timedelta(days=180)
                cursor.execute('''
                    INSERT INTO reminders (user_id, reminder_type, due_date, message)
                    VALUES (?, ?, ?, ?)
                ''', (user_id, reminder, due_date.strftime('%Y-%m-%d'), f"该进行{reminder}了"))
        
        db.commit()
        db.close()
        
        session['user_id'] = user_id
        session['username'] = username
        
        return jsonify({'success': True, 'redirect': url_for('index')})
    
    except sqlite3.IntegrityError as e:
        return jsonify({'success': False, 'message': f'数据库错误: {str(e)}'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'注册失败: {str(e)}'})

@app.route('/logout')
def logout():
    """退出登录"""
    session.clear()
    return redirect(url_for('index'))

@app.route('/api/symptom')
def query_symptom():
    """症状查询API"""
    symptom_name = request.args.get('q', '').strip()
    
    if not symptom_name:
        return jsonify({'error': '请输入症状关键词'})
    
    # 记录搜索历史
    if 'user_id' in session:
        try:
            db = get_db()
            cursor = db.cursor()
            cursor.execute('INSERT INTO search_history (user_id, symptom) VALUES (?, ?)',
                          (session['user_id'], symptom_name))
            db.commit()
            db.close()
        except Exception as e:
            print(f"记录搜索历史失败: {e}")
    
    # 关键词匹配搜索
    results = []
    for item in KNOWLEDGE.get('症状库', []):
        symptom_text = item.get('症状', '')
        
        # 完全匹配
        if symptom_name == symptom_text:
            results.append(item)
        # 部分匹配
        elif symptom_name in symptom_text or symptom_text in symptom_name:
            results.append(item)
        # 相关症状匹配
        elif any(symptom_name in cause.get('原因', '') for cause in item.get('可能原因', [])):
            results.append(item)
    
    # 如果没找到，尝试模糊匹配
    if not results:
        for item in KNOWLEDGE.get('症状库', []):
            for cause in item.get('可能原因', []):
                if symptom_name in cause.get('原因', '') or cause.get('原因', '') in symptom_name:
                    results.append(item)
                    break
    
    return jsonify({
        'query': symptom_name,
        'count': len(results),
        'results': results[:5]  # 最多返回5条
    })

@app.route('/api/care_plan')
@login_required
def get_care_plan():
    """获取个性化护理计划"""
    user_id = session['user_id']
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT age, has_history FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    db.close()
    
    if not user:
        return jsonify({'error': '用户不存在'})
    
    age = user['age'] if user['age'] else 0
    history = user['has_history'] or ''
    
    # 确定用户类型
    if age > 0:
        if age <= 12:
            user_type = "儿童"
            if age <= 3:
                age_key = "0-3岁"
            elif age <= 6:
                age_key = "3-6岁"
            else:
                age_key = "7-12岁"
        elif age >= 60:
            user_type = "老人"
            age_key = "通用"
        else:
            user_type = "成人"
            if "牙周炎" in history or "牙周病" in history:
                age_key = "有牙周病史"
            elif "怀孕" in history or "孕妇" in history:
                age_key = "孕妇"
            else:
                age_key = "通用"
    else:
        user_type = "成人"
        age_key = "通用"
    
    # 获取护理计划
    plans = KNOWLEDGE.get('护理计划', {}).get(user_type, {}).get(age_key, [])
    
    # 获取未完成的提醒
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''
        SELECT reminder_type, due_date, message 
        FROM reminders 
        WHERE user_id = ? AND notified = 0 AND due_date <= date('now', '+7 days')
        ORDER BY due_date
    ''', (user_id,))
    reminders = cursor.fetchall()
    db.close()
    
    return jsonify({
        'user_type': user_type,
        'age_group': age_key,
        'plans': plans,
        'reminders': [dict(reminder) for reminder in reminders],
        'next_checkup': '3个月后' if user_type == "儿童" else '6个月后'
    })

@app.route('/api/reminders')
@login_required
def get_reminders():
    """获取所有提醒"""
    user_id = session['user_id']
    
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''
        SELECT id, reminder_type, due_date, message, notified
        FROM reminders 
        WHERE user_id = ? 
        ORDER BY due_date
    ''', (user_id,))
    reminders = cursor.fetchall()
    db.close()
    
    return jsonify([dict(rem) for rem in reminders])

@app.route('/api/profile/update', methods=['POST'])
@login_required
def update_profile():
    """更新用户个人信息"""
    user_id = session['user_id']
    data = request.get_json()
    
    try:
        name = data.get('name', '')
        gender = data.get('gender', '')
        birth_date = data.get('birth', data.get('birth_date', ''))
        phone = data.get('phone', '')
        email = data.get('email', '')
        
        # 验证必填字段
        if not name:
            return jsonify({'success': False, 'message': '姓名不能为空'})
        
        # 计算年龄（如果有出生日期）
        age = None
        if birth_date:
            try:
                birth_date_obj = datetime.strptime(birth_date, '%Y-%m-%d')
                current_date = datetime.now()
                calculated_age = current_date.year - birth_date_obj.year
                if (current_date.month, current_date.day) < (birth_date_obj.month, birth_date_obj.day):
                    calculated_age -= 1
                age = calculated_age
            except Exception as e:
                print(f"解析出生日期失败: {birth_date}, 错误: {e}")
                age = None
        
        print(f"更新用户 {user_id}: name={name}, gender={gender}, birth_date={birth_date}, phone={phone}, email={email}, age={age}")
        
        db = get_db()
        cursor = db.cursor()
        
        # 更新用户信息
        cursor.execute('''
            UPDATE users 
            SET name = ?, gender = ?, birth_date = ?, phone = ?, email = ?, age = ?
            WHERE id = ?
        ''', (name, gender, birth_date, phone, email, age, user_id))
        
        db.commit()
        db.close()
        
        return jsonify({'success': True, 'message': '个人信息更新成功'})
        
    except Exception as e:
        print(f"更新用户信息失败: {e}")
        return jsonify({'success': False, 'message': f'保存失败: {str(e)}'})

@app.route('/api/profile/get')
@login_required
def get_profile():
    """获取用户个人信息"""
    user_id = session['user_id']
    
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        db.close()
        
        if not user:
            return jsonify({'success': False, 'message': '用户不存在'})
        
        # 转换为字典
        user_dict = dict(user)
        
        return jsonify({
            'success': True,
            'data': {
                'name': user_dict.get('name', user_dict.get('username', '')),
                'gender': user_dict.get('gender', ''),
                'birth': user_dict.get('birth_date', ''),
                'phone': user_dict.get('phone', ''),
                'email': user_dict.get('email', ''),
                'age': user_dict.get('age', ''),
                'has_history': user_dict.get('has_history', ''),
                'allergy': user_dict.get('allergy', ''),
                'username': user_dict.get('username', ''),
                'create_time': user_dict.get('create_time', '')
            }
        })
        
    except Exception as e:
        print(f"获取用户信息失败: {e}")
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/dental_records')
@login_required
def get_dental_records():
    """获取牙齿记录"""
    user_id = session['user_id']
    
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            SELECT * FROM dental_records 
            WHERE user_id = ? 
            ORDER BY diagnosis_date DESC
        ''', (user_id,))
        records = cursor.fetchall()
        db.close()
        
        return jsonify({
            'success': True,
            'records': [dict(record) for record in records]
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/dental_records/add', methods=['POST'])
@login_required
def add_dental_record():
    """添加牙齿记录"""
    user_id = session['user_id']
    data = request.get_json()
    
    try:
        tooth_position = data.get('tooth_position', '')
        problem_type = data.get('problem_type', '')
        diagnosis_date = data.get('diagnosis_date', '')
        notes = data.get('notes', '')
        
        if not tooth_position or not problem_type:
            return jsonify({'success': False, 'message': '牙齿位置和问题类型不能为空'})
        
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO dental_records (user_id, tooth_position, problem_type, diagnosis_date, notes)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, tooth_position, problem_type, diagnosis_date, notes))
        
        db.commit()
        db.close()
        
        return jsonify({'success': True, 'message': '牙齿记录添加成功'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/mark_reminder_done/<int:reminder_id>', methods=['POST'])
@login_required
def mark_reminder_done(reminder_id):
    """标记提醒为已完成"""
    user_id = session['user_id']
    
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            UPDATE reminders SET notified = 1 
            WHERE id = ? AND user_id = ?
        ''', (reminder_id, user_id))
        db.commit()
        
        affected = cursor.rowcount
        db.close()
        
        if affected > 0:
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'message': '更新失败'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/search_history')
@login_required
def get_search_history():
    """获取搜索历史"""
    user_id = session['user_id']
    
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            SELECT symptom, search_time 
            FROM search_history 
            WHERE user_id = ? 
            ORDER BY search_time DESC 
            LIMIT 20
        ''', (user_id,))
        history = cursor.fetchall()
        db.close()
        
        return jsonify([dict(item) for item in history])
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/educate/<category>')
def get_educate(category):
    """获取科普知识"""
    if category == 'all':
        return jsonify(KNOWLEDGE.get('科普知识', {}))
    elif category in KNOWLEDGE.get('科普知识', {}):
        return jsonify(KNOWLEDGE['科普知识'][category])
    else:
        return jsonify({'error': '未找到该分类的科普知识'})

@app.route('/api/hospitals')
def get_hospitals():
    """获取口腔医院信息（示例数据）"""
    hospitals = [
        {
            "name": "北京大学口腔医院",
            "address": "北京市海淀区中关村南大街22号",
            "phone": "010-62179977",
            "specialty": "综合口腔、正畸、种植"
        },
        {
            "name": "上海第九人民医院口腔科",
            "address": "上海市黄浦区制造局路639号",
            "phone": "021-23271699",
            "specialty": "口腔颌面外科、种植"
        },
        {
            "name": "华西口腔医院",
            "address": "四川省成都市人民南路三段14号",
            "phone": "028-85501434",
            "specialty": "综合口腔、儿童口腔"
        }
    ]
    
    return jsonify(hospitals[:10])

@app.route('/api/quick_test', methods=['POST'])
def quick_test():
    """快速自测"""
    data = request.json
    answers = data.get('answers', {})
    
    # 计算分数
    score = 0
    advice = []
    
    # 刷牙频率
    brush_freq = answers.get('brush_freq', '0')
    if brush_freq == '2':
        score += 2
    elif brush_freq == '1':
        score += 1
    else:
        advice.append("建议每天刷牙2次")
    
    # 使用牙线
    floss = answers.get('floss', 'never')
    if floss == 'daily':
        score += 2
    elif floss == 'sometimes':
        score += 1
    else:
        advice.append("建议每天使用牙线")
    
    # 洗牙频率
    cleaning = answers.get('cleaning', 'never')
    if cleaning == 'yearly':
        score += 2
    elif cleaning == 'sometimes':
        score += 1
    else:
        advice.append("建议每年洗牙1-2次")
    
    # 评估结果
    if score >= 5:
        result_level = "良好"
        result_text = "您的口腔卫生习惯很好，请继续保持！"
    elif score >= 3:
        result_level = "一般"
        result_text = "您的口腔卫生习惯有待改善。"
    else:
        result_level = "需要改善"
        result_text = "建议加强口腔卫生习惯，定期检查。"
    
    if advice:
        result_text += " 特别提醒：" + "；".join(advice)
    
    return jsonify({
        'score': score,
        'level': result_level,
        'result': result_text,
        'advice': advice
    })

@app.route('/profile')
@login_required
def profile():
    """个人档案页面"""
    return render_template('profile.html')

@app.route('/educate')
def educate():
    """科普页面"""
    return render_template('educate.html')

# 静态文件路由
@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory('static', filename)

# 数据库迁移路由（用于调试）
@app.route('/api/debug/db')
def debug_db():
    """调试数据库信息"""
    try:
        db = get_db()
        cursor = db.cursor()
        
        # 检查users表结构
        cursor.execute("PRAGMA table_info(users)")
        columns = cursor.fetchall()
        
        # 检查用户数量
        cursor.execute("SELECT COUNT(*) as count FROM users")
        count = cursor.fetchone()['count']
        
        # 获取前5个用户
        cursor.execute("SELECT id, username, name, gender, email, birth_date FROM users LIMIT 5")
        users = cursor.fetchall()
        
        # 检查表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        db.close()
        
        return jsonify({
            'success': True,
            'table_structure': [dict(col) for col in columns],
            'user_count': count,
            'sample_users': [dict(user) for user in users],
            'tables': [table[0] for table in tables]
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# 数据库重置路由（仅在开发环境使用）
@app.route('/api/debug/reset_db')
def reset_db():
    """重置数据库（开发用）"""
    try:
        if os.path.exists('dental.db'):
            os.remove('dental.db')
            print("🗑️ 已删除旧数据库文件")
        
        init_db()
        
        return jsonify({
            'success': True,
            'message': '数据库已重置并重新初始化'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    # 创建必要目录
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    # 初始化数据库
    if not os.path.exists(app.config['DATABASE']):
        print("📊 初始化数据库...")
        init_db()
        print("✅ 数据库初始化完成！")
    else:
        print("📊 数据库已存在")
    
    print("🚀 口腔智能医辅系统启动中...")
    print("🌐 访问地址: http://localhost:5000")
    print("🔧 调试接口: http://localhost:5000/api/debug/db")
    print("🔄 重置数据库: http://localhost:5000/api/debug/reset_db (开发用)")
    app.run(debug=True, host='0.0.0.0', port=5000)