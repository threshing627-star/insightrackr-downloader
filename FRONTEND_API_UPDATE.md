# 前端 API 地址修改指南

## 修改位置

在 `text_index.html` 中找到以下部分并修改：

### 修改 1: /api/download 调用

**原代码（搜索这行）**：
```javascript
const response = await fetch('/api/download', {
```

**改为**：
```javascript
const response = await fetch('https://insightrackr-downloader.onrender.com/api/download', {
```

---

### 修改 2: /api/status 调用

**原代码（搜索这行）**：
```javascript
const response = await fetch(`/api/status/${currentTaskId}`);
```

**改为**：
```javascript
const response = await fetch(`https://insightrackr-downloader.onrender.com/api/status/${currentTaskId}`);
```

---

## 自动修改脚本

如果手动改比较麻烦，可以用这个 Python 脚本自动替换：

```python
#!/usr/bin/env python3
import sys

# 读取文件
with open('text_index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 替换 API 地址（将 YOUR_RENDER_URL 替换为实际 URL）
backend_url = 'https://insightrackr-downloader.onrender.com'
content = content.replace("'/api/download'", f"'{backend_url}/api/download'")
content = content.replace('`/api/status/', f'`{backend_url}/api/status/')

# 写回文件
with open('text_index.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ API 地址已更新")
```

---

## 修改后验证

修改完后，检查是否有这些行：
```javascript
'https://insightrackr-downloader.onrender.com/api/download'
'https://insightrackr-downloader.onrender.com/api/status/'
```

---

## 注意

⚠️ 确保只替换 API 地址，不要改其他代码！
