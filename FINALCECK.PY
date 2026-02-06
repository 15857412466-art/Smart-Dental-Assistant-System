from flask import Flask, request, jsonify
import json
import os

app = Flask(__name__)

# 强制禁用缓存
@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

# 确保知识库正确加载
def load_knowledge():
    try:
        with open('knowledge.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        # 确保有科普知识字段
        if '科普知识' not in data:
            data['科普知识'] = {
                "default": {
                    "标题": "口腔健康基础",
                    "内容": "保持口腔健康的重要性。"
                }
            }
            
        return data
    except Exception as e:
        print(f"加载知识库失败: {e}")
        # 返回默认数据
        return {
            "症状库": [],
            "科普知识": {
                "default": {
                    "标题": "默认科普",
                    "内容": "知识库加载失败，请检查knowledge.json文件格式。"
                }
            }
        }

KNOWLEDGE = load_knowledge()

# 主页 - 包含完整的科普展示
@app.route('/')
def home():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>口腔智能助手 - 修复版</title>
        <link href="https://cdn.bootcdn.net/ajax/libs/twitter-bootstrap/5.1.3/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body { padding: 20px; background-color: #f8f9fa; }
            .edu-card { transition: all 0.3s; margin-bottom: 15px; }
            .edu-card:hover { transform: translateY(-3px); box-shadow: 0 5px 15px rgba(0,0,0,0.1); }
            .loading { color: #666; text-align: center; padding: 40px; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="text-center mb-4">
                <h1 class="text-primary">🦷 口腔智能助手</h1>
                <p class="text-muted">科普知识展示</p>
            </div>
            
            <div class="row">
                <div class="col-md-8">
                    <!-- 科普内容展示区 -->
                    <div class="card">
                        <div class="card-header bg-info text-white">
                            <h4 class="mb-0">📚 口腔健康科普</h4>
                        </div>
                        <div class="card-body">
                            <div id="education-content">
                                <div class="loading">
                                    <div class="spinner-border text-primary" role="status">
                                        <span class="visually-hidden">加载中...</span>
                                    </div>
                                    <p class="mt-2">正在加载科普内容...</p>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="col-md-4">
                    <!-- 系统状态 -->
                    <div class="card mb-3">
                        <div class="card-header bg-success text-white">
                            <h5 class="mb-0">📊 系统状态</h5>
                        </div>
                        <div class="card-body">
                            <p>科普主题数量: <span id="edu-count">加载中...</span></p>
                            <p>知识库状态: <span id="db-status">检查中...</span></p>
                            <button class="btn btn-sm btn-outline-primary" onclick="checkStatus()">刷新状态</button>
                        </div>
                    </div>
                    
                    <!-- 调试信息 -->
                    <div class="card">
                        <div class="card-header bg-warning">
                            <h5 class="mb-0">🐛 调试信息</h5>
                        </div>
                        <div class="card-body">
                            <p><button class="btn btn-sm btn-info" onclick="testApi()">测试API</button></p>
                            <div id="debug-info" class="small text-muted"></div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <script>
        // 页面加载完成后执行
        document.addEventListener('DOMContentLoaded', function() {
            console.log("页面加载完成，开始加载科普...");
            loadAllEducation();
            checkStatus();
        });
        
        // 加载所有科普内容
        async function loadAllEducation() {
            try {
                console.log("请求科普数据...");
                const response = await fetch('/api/education/all');
                console.log("响应状态:", response.status);
                
                if (!response.ok) {
                    throw new Error(`HTTP错误: ${response.status}`);
                }
                
                const data = await response.json();
                console.log("收到数据:", data);
                
                displayEducation(data);
                
            } catch (error) {
                console.error("加载失败:", error);
                document.getElementById('education-content').innerHTML = `
                    <div class="alert alert-danger">
                        <h5>❌ 加载失败</h5>
                        <p>错误信息: ${error.message}</p>
                        <p>请检查控制台获取详细信息。</p>
                        <button class="btn btn-sm btn-warning" onclick="loadAllEducation()">重试</button>
                    </div>
                `;
            }
        }
        
        // 显示科普内容
        function displayEducation(eduData) {
            const container = document.getElementById('education-content');
            
            if (!eduData || Object.keys(eduData).length === 0) {
                container.innerHTML = `
                    <div class="alert alert-warning">
                        <h5>⚠️ 暂无科普内容</h5>
                        <p>知识库中没有找到科普内容，请检查knowledge.json文件。</p>
                    </div>
                `;
                return;
            }
            
            let html = '';
            
            // 遍历所有科普
            for (const [key, item] of Object.entries(eduData)) {
                html += `
                    <div class="edu-card card mb-3">
                        <div class="card-header bg-primary text-white">
                            <h5 class="mb-0">${item.标题 || key}</h5>
                        </div>
                        <div class="card-body">
                            <div style="white-space: pre-line; line-height: 1.6;">
                                ${item.内容 || '暂无详细内容'}
                            </div>
                        </div>
                        <div class="card-footer text-muted small">
                            主题: ${key}
                        </div>
                    </div>
                `;
            }
            
            container.innerHTML = html;
            document.getElementById('edu-count').textContent = Object.keys(eduData).length;
        }
        
        // 检查系统状态
        async function checkStatus() {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();
                
                document.getElementById('db-status').innerHTML = `
                    <span class="text-success">✅ 正常</span>
                `;
                document.getElementById('edu-count').textContent = data.education_count;
                
            } catch (error) {
                document.getElementById('db-status').innerHTML = `
                    <span class="text-danger">❌ 异常: ${error.message}</span>
                `;
            }
        }
        
        // 测试API
        async function testApi() {
            const debugDiv = document.getElementById('debug-info');
            debugDiv.innerHTML = '测试中...';
            
            try {
                // 测试1: 检查API端点
                const response = await fetch('/api/education/all');
                const data = await response.json();
                
                let debugText = `
                    ✅ API测试成功<br>
                    📊 数据条数: ${Object.keys(data).length}<br>
                    🔑 包含的主题: ${Object.keys(data).join(', ')}<br>
                    📄 响应状态: ${response.status}
                `;
                
                debugDiv.innerHTML = debugText;
                
            } catch (error) {
                debugDiv.innerHTML = `
                    ❌ API测试失败<br>
                    📛 错误信息: ${error.message}<br>
                    🔗 请检查网络连接和服务器状态
                `;
            }
        }
        
        // 添加回车搜索支持
        document.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && document.activeElement.id === 'search-input') {
                searchSymptom();
            }
        });
        </script>
    </body>
    </html>
    '''

# API接口 - 确保路径正确
@app.route('/api/education/all')
def get_all_education():
    """获取所有科普知识"""
    try:
        # 重新加载，确保获取最新数据
        KNOWLEDGE = load_knowledge()
        education_data = KNOWLEDGE.get('科普知识', {})
        
        print(f"API返回数据: {len(education_data)} 条科普")
        for key in education_data.keys():
            print(f"  - {key}")
        
        return jsonify(education_data)
    except Exception as e:
        print(f"API错误: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/education/<topic>')
def get_education_topic(topic):
    """获取特定主题的科普"""
    KNOWLEDGE = load_knowledge()
    education = KNOWLEDGE.get('科普知识', {}).get(topic, {})
    return jsonify(education)

@app.route('/api/status')
def get_status():
    """获取系统状态"""
    KNOWLEDGE = load_knowledge()
    return jsonify({
        'status': 'ok',
        'education_count': len(KNOWLEDGE.get('科普知识', {})),
        'timestamp': os.path.getmtime('knowledge.json') if os.path.exists('knowledge.json') else 0
    })

@app.route('/api/debug')
def debug_info():
    """调试信息"""
    return jsonify({
        'current_dir': os.getcwd(),
        'files': os.listdir('.'),
        'knowledge_exists': os.path.exists('knowledge.json'),
        'knowledge_size': os.path.getsize('knowledge.json') if os.path.exists('knowledge.json') else 0
    })

if __name__ == '__main__':
    print("🚀 启动修复版口腔助手...")
    print("📁 当前工作目录:", os.getcwd())
    print("📁 目录内容:", os.listdir('.'))
    
    if os.path.exists('knowledge.json'):
        print("✅ 找到 knowledge.json")
        try:
            with open('knowledge.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
            edu_count = len(data.get('科普知识', {}))
            print(f"📚 科普知识数量: {edu_count}")
            for key in data.get('科普知识', {}).keys():
                print(f"   • {key}")
        except Exception as e:
            print(f"❌ 读取知识库失败: {e}")
    else:
        print("❌ 未找到 knowledge.json")
        # 创建默认文件
        default_data = {
            "科普知识": {
                "口腔卫生": {
                    "标题": "正确刷牙方法",
                    "内容": "1. 每天刷牙两次，每次至少两分钟。\\n2. 使用软毛牙刷，每3个月更换一次。\\n3. 采用巴氏刷牙法，牙刷与牙齿呈45度角。"
                },
                "牙周健康": {
                    "标题": "预防牙周病",
                    "内容": "牙周病的主要症状包括：\\n• 牙龈出血\\n• 牙龈红肿\\n• 口臭\\n• 牙齿松动\\n\\n预防方法：\\n• 定期洗牙\\n• 使用牙线\\n• 戒烟"
                }
            }
        }
        with open('knowledge.json', 'w', encoding='utf-8') as f:
            json.dump(default_data, f, ensure_ascii=False, indent=2)
        print("✅ 已创建默认 knowledge.json")
    
    print("🌐 启动服务器...")
    print("👉 访问地址: http://localhost:5000")
    print("👉 状态检查: http://localhost:5000/api/status")
    print("👉 调试信息: http://localhost:5000/api/debug")
    
    app.run(debug=True, host='0.0.0.0', port=5000)