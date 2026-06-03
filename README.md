# AI 电商营销助手

> 个人项目 | 线上可交互：zhanghaixin.top/ai-marketing

## 架构流程

用户浏览器 → 输入产品名+上传图片 → Flask 后端 → Coze AI Bot → 流式返回方案



## 技术栈
Python · Flask · Coze AI · SSE 流式 API · Nginx · Docker · 阿里云 ECS

## 项目结构
ai-marketing/
├── app.py          # Flask 后端 + Coze API 桥接
├── index.html      # 前端页面
├── images/         # 项目截图
└── history.json    # 查询历史

## 核心功能
- 图片识别：上传产品图，AI 自动识别特征
- 多模式：全套方案 / 只写文案 / 出图 Prompt
- 多平台：Shopee / TikTok Shop / Lazada / 独立站
- 历史记录：自动保存最近 20 条查询

## 效果截图

### Coze Bot 配置
![Coze Bot](./images/电商coze.png)

### AI 生成结果
![AI 结果](./images/ai电商结果图.png)

## 踩坑记录
- Coze API v1→v3 升级
- 推理模型回复在 reasoning_content 字段而非 content
- Nginx 默认 60s 超时需 proxy_read_timeout 120s
