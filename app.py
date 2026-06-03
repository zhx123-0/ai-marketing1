"""AI 电商营销助手 - Flask 后端 + Coze API 桥接"""
from flask import Flask, request, jsonify, send_from_directory
import requests, json

app = Flask(__name__, static_folder='.', static_url_path='')

COZE_BOT_ID = "7647070145538146347"
COZE_TOKEN = "pat_13ZVrE2XuafsklTzmcCq8F9DjllxWqEyob6v5iBlZL23MF1vVyTfQmVqEOx1h3Ri"

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/generate', methods=['POST'])
def generate():
    data = request.json
    prompt = data.get('prompt', '')
    print(f"收到请求: {data.get('product')}", flush=True)

    r = requests.post('https://api.coze.cn/v3/chat',
        headers={'Authorization': f'Bearer {COZE_TOKEN}', 'Content-Type': 'application/json'},
        json={'bot_id': COZE_BOT_ID, 'user_id': 'web-user', 'stream': True,
              'auto_save_history': False,
              'additional_messages': [{'role':'user','content':prompt,'content_type':'text'}]},
        stream=True, timeout=60)

    main_answer = []      # 主要回答（answer 类型）
    follow_ups = []       # 追问建议（follow_up 类型）

    for line in r.iter_lines():
        if not line: continue
        s = line.decode('utf-8')
        if s.startswith('data:'):
            d = s[5:].strip()
            if d == '[DONE]': break
            try:
                evt = json.loads(d)
                etype = evt.get('type', '')
                content = evt.get('content', '')
                if etype == 'answer' and content:
                    main_answer.append(content)
                elif etype == 'follow_up' and content:
                    follow_ups.append(content)
            except: pass

    result = ''.join(main_answer)
    if follow_ups:
        result += '\n\n---\n💡 你可能还想了解：\n'
        for i, f in enumerate(follow_ups[:3], 1):
            result += f'\n{i}. {f}'

    print(f"返回: {len(result)} 字符", flush=True)
    return jsonify({'content': result if result else '❌ AI 无返回，请确认 Bot 人设 Prompt 已配置'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5050)
