"""AI 电商营销助手 - Flask 后端 + Coze API + 图片识别"""
from flask import Flask, request, jsonify, send_from_directory, Response
import requests, json, os
from datetime import datetime

app = Flask(__name__, static_folder='.', static_url_path='')

BOT_ID = "2128406706"
TOKEN = "pat_13ZVrE2XuafsklTzmcCq8F9DjllxWqEyob6v5iBlZL23MF1vVyTfQmVqEOx1h3Ri"
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "history.json")

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/generate', methods=['POST'])
def generate():
    data = request.json
    product = data.get('product', '')
    platform = data.get('platform', '')
    prompt = data.get('prompt', '')
    image = data.get('image', '')

    if image:
        msg_content = json.dumps([
            {'type': 'text', 'text': prompt},
            {'type': 'image_url', 'image_url': {'url': f'data:image/jpeg;base64,{image}'}}
        ])
        messages = [{'role': 'user', 'content': msg_content, 'content_type': 'object_string'}]
    else:
        messages = [{'role': 'user', 'content': prompt, 'content_type': 'text'}]

    r = requests.post('https://api.coze.cn/v3/chat',
        headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json'},
        json={'bot_id': BOT_ID, 'user_id': 'web-user', 'stream': True,
              'auto_save_history': False, 'additional_messages': messages},
        stream=True, timeout=90)

    answer, follow_ups = [], []
    for line in r.iter_lines():
        if not line: continue
        s = line.decode('utf-8')
        if s.startswith('data:'):
            d = s[5:].strip()
            if d == '[DONE]': break
            try:
                evt = json.loads(d)
                c = evt.get('content','')
                if evt.get('type') == 'answer' and c: answer.append(c)
                elif evt.get('type') == 'follow_up' and c: follow_ups.append(c)
            except: pass

    result = ''.join(answer)
    if follow_ups:
        result += '\n\n---\n💡 你可能还想了解：\n'
        for i, f in enumerate(follow_ups[:3], 1): result += f'\n{i}. {f}'

    save_history(product, platform, result)
    return jsonify({'content': result})

@app.route('/api/history', methods=['GET'])
def load_history():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f: return jsonify(json.load(f))
    return jsonify([])

@app.route('/api/export', methods=['POST'])
def export_doc():
    data = request.json
    product = data.get('product', '产品')
    platform = data.get('platform', '电商')
    content = data.get('content', '')
    html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><title>营销方案 - {product}</title>
<style>*{{margin:0;padding:0}}body{{font-family:"Microsoft YaHei",sans-serif;max-width:800px;margin:0 auto;padding:40px 20px;color:#1e293b;line-height:2}}
.cover{{text-align:center;padding:60px 0;border-bottom:3px solid #2563eb;margin-bottom:40px}}
.cover h1{{font-size:32px;color:#1a3a5c}}
h2{{color:#2563eb;font-size:20px;margin:32px 0 16px;padding-left:10px;border-left:4px solid #2563eb}}
.footer{{margin-top:60px;padding-top:20px;border-top:1px solid #cbd5e1;text-align:center;color:#94a3b8;font-size:12px}}</style></head>
<body><div class="cover"><h1>📊 {product} 营销方案</h1>
<p style="color:#64748b">目标平台：{platform} ｜ {datetime.now().strftime('%Y-%m-%d %H:%M')} ｜ AI 生成</p></div>
{content.replace(chr(10),"<br>").replace("## ","<h2>").replace("### ","<h3>")}
<div class="footer"><p>AI 电商营销助手生成 · zhanghaixin.top/ai-marketing</p></div></body></html>'''
    return Response(html, mimetype='text/html',
                    headers={'Content-Disposition': f'attachment; filename="{product}_营销方案_{datetime.now().strftime("%Y%m%d")}.html"'})

def save_history(product, platform, content):
    records = []
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f: records = json.load(f)
        except: pass
    records.append({'product': product, 'platform': platform, 'preview': content[:150].replace('\n',' '), 'content': content, 'time': datetime.now().strftime('%m/%d %H:%M')})
    with open(DATA_FILE, 'w', encoding='utf-8') as f: json.dump(records[-20:], f, ensure_ascii=False, indent=2)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5050)
