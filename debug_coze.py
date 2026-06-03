import requests, json

TOKEN = "pat_13ZVrE2XuafsklTzmcCq8F9DjllxWqEyob6v5iBlZL23MF1vVyTfQmVqEOx1h3Ri"
BOT_ID = "7647070145538146347"

r = requests.post('https://api.coze.cn/v3/chat',
    headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json'},
    json={'bot_id': BOT_ID, 'user_id': 'test', 'stream': True,
          'auto_save_history': False,
          'additional_messages': [{'role':'user','content':'蓝牙耳机营销方案，简短回复50字','content_type':'text'}]},
    stream=True, timeout=30)

print("=== Coze 返回的所有事件 ===")
for line in r.iter_lines():
    if not line: continue
    s = line.decode('utf-8')
    print(s)
print("=== 结束 ===")
