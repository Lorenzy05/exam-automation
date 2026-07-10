from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import json
import subprocess
import sys
import threading
from datetime import datetime
import uuid

app = Flask(__name__)
CORS(app)

# 配置
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB

# 存储任务状态
tasks = {}

class TaskStatus:
    def __init__(self):
        self.status = 'pending'  # pending, running, completed, failed
        self.progress = 0
        self.logs = []
        self.total_questions = 0
        self.current_question = 0
        self.start_time = None
        self.end_time = None
    
    def to_dict(self):
        return {
            'status': self.status,
            'progress': self.progress,
            'logs': self.logs[-50:],  # 只返回最近50条
            'total_questions': self.total_questions,
            'current_question': self.current_question,
            'start_time': self.start_time,
            'end_time': self.end_time
        }

@app.route('/')
def index():
    """主页"""
    return render_template('index.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """上传JSON文件"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': '没有上传文件'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': '文件名为空'}), 400
        
        # 保存文件
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'answers_{timestamp}.json'
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # 验证JSON
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if not isinstance(data, list):
                return jsonify({'success': False, 'error': 'JSON必须是数组格式'}), 400
        
        return jsonify({
            'success': True,
            'filename': filename,
            'count': len(data),
            'message': f'上传成功！共 {len(data)} 道题'
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/run', methods=['POST'])
def run_automation():
    """启动自动化任务"""
    try:
        data = request.json
        mode = data.get('mode', 'json')
        filename = data.get('filename')
        filters = data.get('filters', {})

        filepath = None
        if mode != 'ai_only':
            if not filename:
                return jsonify({'success': False, 'error': '未指定文件名'}), 400

            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            if not os.path.exists(filepath):
                return jsonify({'success': False, 'error': '文件不存在'}), 404
        
        # 生成任务ID
        task_id = str(uuid.uuid4())[:8]
        task = TaskStatus()
        task.status = 'running'
        task.start_time = datetime.now().isoformat()
        
        # 读取题目数量（仅在 JSON 模式下）
        if filepath:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                task.total_questions = len(data)
        else:
            task.logs.append('✨ AI-only 模式：不需要上传 JSON')
        
        tasks[task_id] = task
        
        # 在新线程中运行
        thread = threading.Thread(
            target=run_automation_script,
            args=(task_id, filepath, filters, mode)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'task_id': task_id,
            'message': '自动化已启动，浏览器将自动打开'
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/status/<task_id>', methods=['GET'])
def get_status(task_id):
    """获取任务状态"""
    if task_id not in tasks:
        return jsonify({'success': False, 'error': '任务不存在'}), 404
    
    return jsonify({
        'success': True,
        'task': tasks[task_id].to_dict()
    })

def run_automation_script(task_id, filepath, filters, mode='json'):
    """执行自动化脚本"""
    task = tasks[task_id]
    
    try:
        # 构建命令 - 传递参数给 test.py
        cmd = [
            sys.executable,
            'test.py',
            '--vak', filters.get('vak', 'Wiskunde A'),
            '--niveau', filters.get('niveau', 'vwo'),
            '--jaar', filters.get('jaar', '2023'),
            '--tijdvak', filters.get('tijdvak', '2')
        ]

        if filepath and mode != 'ai_only':
            cmd.extend(['--json', filepath])
        elif mode == 'ai_only':
            task.logs.append('✨ 启动无 JSON 模式：仅选择筛选并点击 AI 按钮')
        
        task.logs.append('🚀 启动自动化...')
        if filepath:
            task.logs.append(f'📂 JSON文件: {filepath}')
        task.logs.append(f'🔍 筛选条件: {filters}')
        task.logs.append('🌐 正在打开浏览器...')
        
        # 执行脚本
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True,
            encoding='utf-8',
            errors='replace',
            cwd=BASE_DIR
        )
        
        # 实时读取输出
        for line in process.stdout:
            if line.strip():
                task.logs.append(line.strip())
                
                # 尝试解析进度
                if '[' in line and ']' in line and '/' in line:
                    try:
                        parts = line.split('[')[1].split(']')[0]
                        current, total = parts.split('/')
                        task.current_question = int(current)
                        task.progress = int(int(current) / int(total) * 100)
                    except:
                        pass
        
        # 等待进程结束
        return_code = process.wait()
        
        if return_code == 0:
            task.status = 'completed'
            task.progress = 100
            task.logs.append('✅ 自动化完成！所有题目已处理')
        else:
            task.status = 'failed'
            task.logs.append(f'❌ 自动化失败，退出码: {return_code}')
        
        task.end_time = datetime.now().isoformat()
    
    except Exception as e:
        task.status = 'failed'
        task.logs.append(f'❌ 错误: {str(e)}')
        task.end_time = datetime.now().isoformat()

if __name__ == '__main__':
    print('='*60)
    print('🚀 考试答案自动填充器 - Flask服务器')
    print('='*60)
    print('📌 访问地址: http://localhost:5000')
    print('📌 按 Ctrl+C 停止服务器')
    print('='*60)
    app.run(debug=True, host='0.0.0.0', port=5000)