# 无人落叶清扫车系统 - 部署指南

## 🚀 快速部署

### 前置条件
- Python 3.8+
- Node.js 14.15.4+
- MySQL 5.7+
- 已安装 requirement.txt 中的依赖

### Step 1: 初始化数据库（可选）

```bash
cd mask-server
python db_init.py
```

**输出示例**:
```
开始初始化数据库...
✓ 清扫任务表创建成功
✓ 清扫车表创建成功
✓ 清扫统计表创建成功
✓ 清扫路径表创建成功
✓ 数据库初始化成功！
```

### Step 2: 启动后端服务

```bash
cd mask-server
python main.py
```

**启动成功标志**:
```
INFO:     Started server process [PID]
INFO:     Waiting for application startup.
INFO:     Application startup complete
INFO:     Uvicorn running on http://172.30.40.51:8080 (Press CTRL+C to quit)
```

**API 可访问**:
- 统计: http://localhost:8080/sweeper/statistics
- 任务列表: http://localhost:8080/sweeper/tasks
- 清扫车: http://localhost:8080/sweeper/sweepers

### Step 3: 启动前端应用

新开一个终端窗口：

```bash
cd mask-web
npm run serve
```

**启动成功标志**:
```
  App running at:
  - Local:   http://localhost:8080
  - Network: http://192.168.x.x:8080
```

### Step 4: 访问管理界面

打开浏览器，访问:
```
http://localhost:81/sweeper
```

**首次访问**:
- 可能需要登录（使用现有用户账号）
- 登录后可看到清扫车管理界面

## 📝 配置说明

### 后端配置修改

**修改服务地址/端口** - 编辑 `mask-server/main.py`:

```python
# 修改这一行
uvicorn.run(app='main:app', host='0.0.0.0', port=8080, reload=True)

# host: 0.0.0.0 - 允许外部访问
# port: 8080 - 服务端口（可修改）
# reload: True - 开发模式自动重载
```

### 前端配置修改

**修改API基础URL** - 编辑 `mask-web/src/utils/request.js`:

```javascript
// 找到 baseURL 的配置
const instance = axios.create({
  baseURL: 'http://localhost:8080/api',  // 根据后端地址修改
  timeout: 5000
})
```

**修改前端端口** - 编辑 `mask-web/vue.config.js`:

```javascript
module.exports = {
  devServer: {
    port: 81,  // 修改前端端口
    host: 'localhost'
  }
}
```

## 🧪 验证部署

### 测试后端API

使用 curl 测试:

```bash
# 测试统计数据
curl -X GET "http://localhost:8080/sweeper/statistics"

# 测试任务列表
curl -X GET "http://localhost:8080/sweeper/tasks"

# 注册清扫车
curl -X POST "http://localhost:8080/sweeper/sweeper/register?sweeper_id=TEST_001"
```

### 测试前端应用

```bash
# 1. 确保后端服务运行
# 2. 访问 http://localhost:81/sweeper
# 3. 检查是否看到清扫车管理界面
# 4. 尝试注册新车辆
# 5. 检查数据是否实时更新
```

### 运行单元测试

```bash
cd /home/engine/project
python test_leaf_sweeper.py
```

**预期输出**:
```
test_detect_leaves_basic ... ok
test_detect_leaves_image_not_found ... ok
test_plan_sweep_path_basic ... ok
...
----------------------------------------------------------------------
Ran 16 tests in 2.345s

OK
```

## 🔧 常见问题排查

### 问题1: 后端无法启动

**错误**: `ModuleNotFoundError: No module named 'cv2'`

**解决**:
```bash
# 激活虚拟环境
source .venv/bin/activate

# 安装依赖
pip install -r requirement.txt

# 再次运行
python mask-server/main.py
```

### 问题2: 数据库连接失败

**错误**: `pymysql.err.OperationalError: (2003, "Can't connect to MySQL server")`

**解决**:
```bash
# 检查MySQL是否运行
sudo service mysql status

# 启动MySQL
sudo service mysql start

# 检查连接参数 (mask-server/routes/leaf_sweeper.py)
# 确保主机、用户、密码、数据库名称正确
```

### 问题3: 前端无法连接后端

**错误**: 网络请求失败，404 Not Found

**解决**:
1. 检查后端是否运行: `curl http://localhost:8080/sweeper/statistics`
2. 检查前端API基础URL配置
3. 检查CORS配置（如有）
4. 查看浏览器开发者工具的Network标签

### 问题4: 图像上传失败

**错误**: 上传超时或返回错误

**解决**:
```bash
# 检查output目录是否存在
ls -la mask-server/output

# 如不存在，创建它
mkdir -p mask-server/output
chmod 755 mask-server/output

# 检查权限
ls -la mask-server/output
```

### 问题5: 前端页面空白

**错误**: 访问 http://localhost:81/sweeper 页面空白

**解决**:
1. 检查浏览器控制台错误
2. 确认已登录
3. 硬刷浏览器: Ctrl+Shift+R (Windows) 或 Cmd+Shift+R (Mac)
4. 清除浏览器缓存

## 📊 性能优化

### 后端优化

1. **启用缓存**:
```python
# 在 mask-server/routes/leaf_sweeper.py 中使用缓存
from fastapi_cache import FastAPICache

@leaf_sweeper_router.get("/statistics")
@cached(expire=300)  # 缓存5分钟
async def get_statistics():
    ...
```

2. **异步处理**:
```python
# 使用后台任务处理长时间操作
from fastapi import BackgroundTasks

@leaf_sweeper_router.post("/upload_map")
async def upload_map(file: UploadFile, background_tasks: BackgroundTasks):
    background_tasks.add_task(process_image, file_path)
    return {"status": "processing"}
```

### 前端优化

1. **减少API调用频率**:
```javascript
// 在 mask-web/src/views/sweeper/index.vue 中
setInterval(() => {
    this.loadData()
}, 30000)  // 改为30秒更新一次
```

2. **启用虚拟列表**:
```vue
<!-- 对于大量数据使用虚拟列表 -->
<el-table v-virtual="tasks" :data="tasks">
  ...
</el-table>
```

## 🔐 安全建议

1. **修改默认密码**:
```sql
-- 修改MySQL root密码
ALTER USER 'root'@'localhost' IDENTIFIED BY 'new_password';
```

2. **设置环境变量**:
```bash
# 创建 .env 文件
echo "DB_HOST=localhost" > .env
echo "DB_USER=root" >> .env
echo "DB_PASSWORD=password" >> .env
echo "DB_NAME=mask" >> .env
```

3. **启用HTTPS**:
```python
# 使用 Uvicorn 的 SSL 选项
uvicorn.run(
    app='main:app',
    host='0.0.0.0',
    port=8443,
    ssl_keyfile='key.pem',
    ssl_certfile='cert.pem'
)
```

4. **API 认证**:
```python
# 在路由中添加认证装饰器
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer

security = HTTPBearer()

@leaf_sweeper_router.get("/tasks")
async def list_tasks(credentials = Depends(security)):
    # 验证令牌
    ...
```

## 📦 生产部署

### 使用 Docker

**Dockerfile**:
```dockerfile
FROM python:3.8

WORKDIR /app

COPY requirement.txt .
RUN pip install -r requirement.txt

COPY mask-server/ ./mask-server/

CMD ["python", "mask-server/main.py"]
```

**构建和运行**:
```bash
# 构建镜像
docker build -t leaf-sweeper-server .

# 运行容器
docker run -p 8080:8080 leaf-sweeper-server
```

### 使用 Gunicorn + Nginx

**启动 Gunicorn**:
```bash
cd mask-server
gunicorn -w 4 -b 0.0.0.0:8000 main:app
```

**Nginx 配置** (`/etc/nginx/sites-available/sweeper`):
```nginx
server {
    listen 80;
    server_name sweeper.example.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /sweeper/output {
        alias /path/to/output;
    }
}
```

## 🔄 持续集成

### GitHub Actions 示例

创建 `.github/workflows/deploy.yml`:

```yaml
name: Deploy

on: [push]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.8
      - name: Install dependencies
        run: pip install -r requirement.txt
      - name: Run tests
        run: python test_leaf_sweeper.py
```

## 📈 监控和日志

### 启用日志记录

```python
# 在 mask-server/main.py 中
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)
```

### 日志查看

```bash
# 查看最近的日志
tail -f mask-server/access.log

# 搜索特定错误
grep "ERROR" mask-server/error.log
```

## 🆘 获取帮助

1. **查看完整文档**: `LEAF_SWEEPER_README.md`
2. **查看实现总结**: `IMPLEMENTATION_SUMMARY.md`
3. **运行示例**: `python leaf_sweeper_example.py`
4. **查看测试**: `test_leaf_sweeper.py`

## ✅ 部署检查清单

在部署到生产环境前，请检查：

- [ ] 数据库初始化完成
- [ ] 所有依赖已安装
- [ ] 环境变量已配置
- [ ] 后端服务可正常启动
- [ ] 前端应用可正常加载
- [ ] API端点可访问
- [ ] 图像上传功能正常
- [ ] 落叶检测算法正常
- [ ] 路径规划功能正常
- [ ] 前端界面显示正常
- [ ] 数据实时更新正常
- [ ] 单元测试通过
- [ ] 性能测试通过
- [ ] 安全配置完成
- [ ] 备份策略已制定

---

**部署状态**: ✅ 准备完毕

一旦完成上述所有步骤，您的无人落叶清扫车系统就已准备好供使用！
