# InsightTrackr 视频下载器 - Render 部署指南

## 部署步骤

### 1. 准备工作
- GitHub 账号（用来部署）
- Render.com 账号（免费注册）

### 2. 上传代码到 GitHub

```bash
# 进入扒素材脚本目录
cd /Users/fy/Desktop/html/扒素材脚本

# 初始化 git（如果还没有）
git init
git add insightrackr_web_v2_render.py requirements.txt Procfile
git commit -m "Prepare for Render deployment"

# 上传到 GitHub
# 1. 在 GitHub 创建新仓库：insightrackr-downloader
# 2. 按照 GitHub 提示推送代码
git remote add origin https://github.com/YOUR_USERNAME/insightrackr-downloader.git
git branch -M main
git push -u origin main
```

### 3. 在 Render 上部署

1. 访问 https://render.com
2. 登录或注册
3. 点击「New +」→ 「Web Service」
4. 选择「Connect a repository」
5. 连接你的 GitHub 仓库
6. 配置：
   - **Name**: `insightrackr-downloader`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python insightrackr_web_v2_render.py`
7. 点击「Create Web Service」
8. 等待部署完成（2-3 分钟）

### 4. 获取部署 URL

部署成功后，Render 会给你一个 URL，类似：
```
https://insightrackr-downloader.onrender.com
```

**记住这个 URL，接下来要用到**

### 5. 更新前端代码

需要修改 Netlify 上的 `index.html`，把所有 API 调用地址从本地改为云服务 URL：

找到这几行代码并修改：

```javascript
// 原本（本地）：
const response = await fetch('/api/download', {

// 改为（云服务）：
const response = await fetch('https://insightrackr-downloader.onrender.com/api/download', {
```

需要改的 API 调用：
- `/api/download` → `https://insightrackr-downloader.onrender.com/api/download`
- `/api/status/` → `https://insightrackr-downloader.onrender.com/api/status/`

### 6. 重新部署前端到 Netlify

1. 修改 `netlify_deploy_text_index_unified_20261208/index.html`
2. 重新上传到 Netlify
3. 完成！

---

## 注意事项

⚠️ **Render 免费层限制**：
- 每月 750 小时运行时间（足够长期运行）
- 15 分钟无请求会自动休眠（再次请求时自动唤醒）
- 需要验证支付方式（不会扣费）

✅ **优势**：
- 完全免费
- 24/7 运行
- 其他人随时可用
- 无需本地开启服务

---

## 测试

部署成功后，可以测试 API：

```bash
# 获取系统路径（测试连接）
curl https://insightrackr-downloader.onrender.com/api/system-paths
```

如果返回 JSON，说明部署成功！

---

## 常见问题

**Q: 部署后其他人能看到我的 TOKEN 吗？**
A: 不会。TOKEN 在后端代码中，前端无法访问。

**Q: 如何更新后端代码？**
A: 只需推送到 GitHub，Render 会自动部署最新代码。

**Q: 15 分钟无请求休眠会影响下载吗？**
A: 不会。休眠只是在没有请求时省电。用户请求时立即唤醒。

---

## 快速检查清单

- [ ] GitHub 仓库已创建
- [ ] 代码已推送到 GitHub
- [ ] Render 部署成功
- [ ] 获得部署 URL
- [ ] 前端 API 地址已更新
- [ ] 重新部署到 Netlify
- [ ] 测试下载功能
