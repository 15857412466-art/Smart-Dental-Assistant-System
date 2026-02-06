# 🦷 口腔智能助手

一个基于Flask的口腔健康智能辅助系统，提供症状分析、个性化护理计划、口腔科普等功能。

![口腔智能助手](https://img.shields.io/badge/版本-1.0.0-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![Flask](https://img.shields.io/badge/Flask-2.3+-red)
![License](https://img.shields.io/badge/许可证-MIT-lightgrey)

## ✨ 功能特性

### 🩺 核心功能
- **智能症状分析**：输入口腔症状，获取可能原因、应急处理和就医建议
- **个性化护理计划**：根据用户年龄、病史生成专属护理计划
- **口腔健康科普**：全面的口腔健康知识库，分类清晰
- **健康自测问卷**：快速评估口腔健康状况
- **医院推荐**：全国知名口腔医院信息

### 👤 用户功能
- 用户注册登录系统
- 个人健康档案管理
- 牙齿健康记录
- 智能提醒系统（洗牙、检查等）
- 搜索历史记录

## 🚀 快速开始

### 环境要求
- Python 3.8+
- SQLite3
- 现代浏览器（Chrome/Firefox/Edge）

### 安装步骤

1. **克隆项目**
```bash
git clone <项目地址>
cd dental-assistant
```

2. **安装依赖**
```bash
pip install flask sqlite3
```

或者使用 requirements.txt：
```bash
pip install -r requirements.txt
```

3. **初始化数据库**
```bash
python migrate_db.py
```

4. **启动应用**
```bash
python app.py
```

5. **访问应用**
打开浏览器访问：http://localhost:5000

### 首次使用
1. 点击右上角"注册"按钮
2. 填写基本信息（用户名、密码必填）
3. 登录后即可使用所有功能

## 📁 项目结构

```
dental-assistant/
├── app.py                 # 主应用文件
├── migrate_db.py          # 数据库迁移脚本
├── knowledge.json         # 知识库数据
├── dental.db             # SQLite数据库
├── requirements.txt       # Python依赖
├── templates/            # HTML模板
│   ├── index.html        # 主页
│   ├── educate.html      # 科普页面
│   └── profile.html      # 个人档案
└── README.md            # 项目说明
```

## 🔧 技术栈

- **后端框架**：Flask
- **数据库**：SQLite3
- **前端**：Bootstrap 5 + jQuery
- **图标库**：Font Awesome 6
- **数据处理**：JSON

## 📊 数据库设计

### 主要数据表
- `users` - 用户信息表
- `dental_records` - 牙齿记录表
- `reminders` - 提醒事项表
- `search_history` - 搜索历史表

### 知识库结构
- 症状库：50+常见口腔症状
- 科普知识：8大类口腔健康知识
- 护理计划：儿童/成人/老人分级护理
- 常见问题：紧急处理指南

## 🌐 API接口

### 主要API端点
```
GET  /api/symptom          # 症状查询
GET  /api/care_plan        # 获取护理计划
GET  /api/educate/all      # 获取所有科普
POST /api/quick_test       # 健康自测
GET  /api/hospitals        # 获取医院信息
GET  /api/profile/get      # 获取个人信息
POST /api/profile/update   # 更新个人信息
```

## 🎯 使用场景

### 个人用户
- 遇到口腔问题时快速获取指导
- 管理个人口腔健康档案
- 学习口腔保健知识
- 制定个性化护理计划

### 医疗辅助
- 为患者提供初步症状分析
- 健康教育材料获取
- 就医前的准备工作

## 🔒 安全特性

- 密码哈希加密存储
- 会话管理安全
- SQL注入防护
- XSS攻击防护
- CSRF保护

## 📱 响应式设计

- 支持桌面端和移动端
- 自适应布局
- 触摸友好的界面
- 离线功能支持

## 🚧 开发指南

### 本地开发
1. 安装开发依赖
```bash
pip install -r requirements-dev.txt
```

2. 运行开发服务器
```bash
python app.py
```

3. 访问调试页面
```
http://localhost:5000/api/debug/db
```

### 数据库操作
```bash
# 重置数据库（开发用）
http://localhost:5000/api/debug/reset_db

# 查看数据库状态
http://localhost:5000/api/debug/db
```

### 添加新症状
编辑 `knowledge.json` 文件，在 `症状库` 数组中添加新症状数据。

## 🐛 故障排除

### 常见问题

1. **无法注册用户**
   - 检查数据库是否初始化
   - 查看控制台错误信息
   - 运行 `python migrate_db.py`

2. **页面加载错误**
   - 检查 templates 目录是否存在
   - 确认 Flask 版本兼容性
   - 查看浏览器控制台错误

3. **API请求失败**
   - 检查网络连接
   - 确认服务器是否运行
   - 查看 Flask 控制台输出

### 调试工具
```bash
# 查看详细错误日志
export FLASK_ENV=development
python app.py
```

## 📈 未来计划

### 功能增强
- [ ] 多语言支持
- [ ] 在线问诊功能
- [ ] 预约挂号系统
- [ ] 移动端APP
- [ ] 人工智能诊断

### 技术升级
- [ ] Docker容器化
- [ ] 云数据库支持
- [ ] API文档自动生成
- [ ] 性能监控

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 发起 Pull Request

### 开发规范
- 遵循 PEP 8 代码规范
- 编写清晰的提交信息
- 添加必要的测试用例
- 更新相关文档

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 👥 作者

**fx2466 from hmc**

- 项目发起：口腔健康科技
- 技术支持：开源社区
- 医学指导：专业牙科医生

## 🙏 致谢

- Flask 框架及其社区
- Bootstrap 前端框架
- 所有贡献者和用户
- 提供医学指导的专家


---

**健康提示**：本系统提供的信息仅供参考，不能替代专业医疗建议。如有严重症状，请及时就医。

**最后更新**：2026-2-6
**版本**：1.0.0
