# 无人落叶清扫车系统

## 📋 项目概述

本系统是一个完整的无人落叶清扫车管理平台，集成了计算机视觉、路径规划和实时车辆管理功能。系统能够：

- 🍂 **自动检测落叶** - 使用计算机视觉技术识别地面上的落叶
- 🛤️ **智能路径规划** - 为清扫车生成最优清扫路线
- 📊 **实时监控** - 监控清扫车的位置、电池、状态等实时数据
- 📈 **数据分析** - 提供清扫任务的统计分析报告

## 🏗️ 系统架构

### 后端服务 (mask-server)

#### 核心模块：`leaf_sweeper.py`

包含以下API端点：

##### 1. 地图上传与落叶检测

```
POST /sweeper/upload_map
```

**功能**：上传清扫区域的地图图像

**请求参数**：
- `file`: 图像文件 (multipart/form-data)

**响应示例**：
```json
{
  "map_id": "tmpXXXXXX.jpg",
  "detection": {
    "leaf_count": 45,
    "coverage_area": 12.5,
    "image_size": {"width": 640, "height": 480}
  },
  "sweep_path": {
    "path": [
      {"x": 0, "y": 0},
      {"x": 100, "y": 0},
      ...
    ],
    "total_distance": 2540.25,
    "estimated_time": 2540.25
  },
  "map_url": "/output/tmpXXXXXX.jpg"
}
```

##### 2. 任务管理

###### 创建任务
```
POST /sweeper/create_task?area_name=xxx&map_id=yyy
```

###### 获取任务列表
```
GET /sweeper/tasks?status=pending
```

可选的状态值：
- `pending` - 待处理
- `in_progress` - 进行中
- `completed` - 已完成
- `failed` - 失败

###### 获取任务详情
```
GET /sweeper/task/{task_id}
```

###### 更新任务状态
```
PUT /sweeper/task/{task_id}/status?new_status=completed
```

##### 3. 清扫车管理

###### 注册清扫车
```
POST /sweeper/sweeper/register?sweeper_id=SWEEPER_001
```

###### 获取清扫车状态
```
GET /sweeper/sweeper/{sweeper_id}
```

**响应示例**：
```json
{
  "sweeper_id": "SWEEPER_001",
  "status": "working",
  "current_task": "TASK_20231117120000_1234",
  "battery_level": 85,
  "position": {"x": 150.5, "y": 200.3},
  "last_update": "2023-11-17T12:00:30.123456"
}
```

###### 获取所有清扫车
```
GET /sweeper/sweepers
```

###### 更新清扫车位置
```
PUT /sweeper/sweeper/{sweeper_id}/position?x=100&y=200&battery=85
```

###### 分配任务给清扫车
```
PUT /sweeper/sweeper/{sweeper_id}/task?task_id=TASK_xxxxx
```

##### 4. 统计数据

```
GET /sweeper/statistics
```

**响应示例**：
```json
{
  "tasks": {
    "total": 10,
    "completed": 7,
    "in_progress": 2
  },
  "leaves": {
    "total_detected": 325,
    "total_coverage_area": 45.8
  },
  "sweepers": {
    "registered": 3,
    "active": 2
  }
}
```

## 🖥️ 前端应用

### Vue 管理面板

#### 页面地址：`http://localhost:81/sweeper`

#### 功能模块

1. **统计仪表盘**
   - 显示总任务数、已完成任务、活跃车辆、检测落叶总数

2. **任务管理**
   - 列表查看所有清扫任务
   - 新建任务：上传地图、输入区域名称
   - 查看任务详情：检测结果、落叶数量、覆盖面积
   - 更新任务状态

3. **车辆管理**
   - 显示所有注册的清扫车
   - 实时显示车辆状态：电量、当前任务
   - 注册新车辆

## 💾 数据库

### 初始化数据库

```bash
python mask-server/db_init.py
```

### 表结构

#### `sweep_tasks` - 清扫任务表
```sql
CREATE TABLE sweep_tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task_id VARCHAR(50) UNIQUE NOT NULL,
    area_name VARCHAR(100) NOT NULL,
    image_url VARCHAR(255),
    status VARCHAR(20) DEFAULT 'pending',
    leaf_count INT DEFAULT 0,
    coverage_area FLOAT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL
);
```

#### `sweeper_vehicles` - 清扫车表
```sql
CREATE TABLE sweeper_vehicles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sweeper_id VARCHAR(50) UNIQUE NOT NULL,
    status VARCHAR(20) DEFAULT 'idle',
    current_task VARCHAR(50),
    battery_level INT DEFAULT 100,
    position_x FLOAT DEFAULT 0,
    position_y FLOAT DEFAULT 0,
    last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
```

#### `sweep_statistics` - 统计表
```sql
CREATE TABLE sweep_statistics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    date DATE NOT NULL UNIQUE,
    total_leaves INT DEFAULT 0,
    total_coverage FLOAT DEFAULT 0,
    total_tasks INT DEFAULT 0,
    completed_tasks INT DEFAULT 0
);
```

## 🚀 快速开始

### 1. 启动后端服务

```bash
cd mask-server
python main.py
```

后端服务将在 `http://localhost:8080` 上运行

### 2. 启动前端应用

```bash
cd mask-web
npm install
npm run serve
```

前端应用将在 `http://localhost:81` 上运行

### 3. 示例工作流

#### 创建清扫任务
```python
import requests

# 上传地图
with open('map.jpg', 'rb') as f:
    resp = requests.post(
        'http://localhost:8080/sweeper/upload_map',
        files={'file': f}
    )
    map_id = resp.json()['map_id']

# 创建任务
resp = requests.post(
    'http://localhost:8080/sweeper/create_task',
    params={'area_name': '公园A区', 'map_id': map_id}
)
task_id = resp.json()['task_id']
print(f"创建任务: {task_id}")
```

#### 注册清扫车
```python
resp = requests.post(
    'http://localhost:8080/sweeper/sweeper/register',
    params={'sweeper_id': 'SWEEPER_001'}
)
print(resp.json())
```

#### 分配任务
```python
resp = requests.put(
    'http://localhost:8080/sweeper/sweeper/SWEEPER_001/task',
    params={'task_id': task_id}
)
print(resp.json())
```

#### 更新车辆位置
```python
resp = requests.put(
    'http://localhost:8080/sweeper/sweeper/SWEEPER_001/position',
    params={'x': 100.5, 'y': 200.3, 'battery': 85}
)
print(resp.json())
```

## 🔍 落叶检测算法

### 工作原理

1. **颜色空间转换** - 将图像从BGR转换到HSV颜色空间
2. **颜色范围定义** - 定义落叶的典型颜色范围（黄色、棕色、红色）
3. **掩码生成** - 提取匹配颜色范围的像素
4. **形态学操作** - 应用开运算和闭运算以清理噪声
5. **轮廓检测** - 识别落叶的轮廓
6. **面积过滤** - 过滤过小或过大的轮廓
7. **结果统计** - 计算落叶数量和覆盖面积

### 参数调整

在 `routes/leaf_sweeper.py` 中的 `detect_leaves` 函数中，可以调整以下参数：

```python
# 颜色范围定义
lower_brown = np.array([10, 50, 50])
upper_brown = np.array([25, 255, 255])

# 形态学操作的核大小
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

# 轮廓面积范围
if 50 < area < 10000:  # 调整范围以适应不同尺寸的落叶
    valid_contours.append(contour)
```

## 🛤️ 路径规划算法

### 网格覆盖算法

系统使用行扫描（lawnmower）路径规划算法：

1. 将清扫区域划分为网格
2. 从左到右或从右到左扫描每行
3. 交替方向以实现完整覆盖
4. 计算总距离和预计时间

### 工作流程

```
┌───────────────────────┐
│ START                 │
└─────────┬─────────────┘
          │
    ┌─────▼─────┐
    │ SWEEP ──►  │
    │    ROW 1   │
    └─────┬─────┘
          │
    ┌─────▼─────┐
    │    ◄──    │
    │  ROW 2    │
    └─────┬─────┘
          │
    ┌─────▼─────┐
    │ SWEEP ──►  │
    │    ROW 3   │
    └─────┬─────┘
          │
    ┌─────▼─────┐
    │   END      │
    └───────────┘
```

## 📊 前端数据可视化

### 实时刷新

前端每5秒自动刷新一次数据：
- 任务列表
- 车辆状态
- 统计数据

### 状态指示

**任务状态颜色**：
- 待处理：蓝色
- 进行中：黄色
- 已完成：绿色
- 失败：红色

**车辆状态颜色**：
- 空闲：绿色
- 工作中：黄色
- 充电中：蓝色
- 错误：红色

## ⚙️ 配置文件

### 后端配置

在 `mask-server/main.py` 中修改：

```python
# 服务器地址和端口
uvicorn.run(app='main:app', host='172.30.40.51', port=8080, reload=True)
```

### 前端配置

在 `mask-web/src/utils/request.js` 中配置API基础URL

## 📝 API 测试

### 使用 curl 测试

```bash
# 注册清扫车
curl -X POST "http://localhost:8080/sweeper/sweeper/register?sweeper_id=TEST_001"

# 获取统计数据
curl -X GET "http://localhost:8080/sweeper/statistics"

# 获取任务列表
curl -X GET "http://localhost:8080/sweeper/tasks?status=pending"
```

### 使用 Postman

1. 创建新的 Collection
2. 导入 API 端点
3. 设置请求参数
4. 执行请求并查看响应

## 🐛 常见问题

### Q1: 图像上传失败
**A**: 检查 `output` 目录是否存在且有写入权限
```bash
mkdir -p mask-server/output
chmod 755 mask-server/output
```

### Q2: 数据库连接失败
**A**: 检查MySQL是否运行，以及连接参数是否正确
```bash
python mask-server/db_init.py
```

### Q3: 前端无法连接后端
**A**: 检查CORS配置和后端服务是否运行

## 📚 参考资源

- [OpenCV 文档](https://docs.opencv.org/)
- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [Vue.js 文档](https://vuejs.org/)
- [Element UI 文档](https://element.eleme.io/)

## 📄 许可证

本项目采用 MIT 许可证

## 👨‍💻 贡献

欢迎提出 Issue 和 Pull Request！

## 📞 联系方式

如有问题或建议，请通过以下方式联系：
- 提交 Issue
- 发送 Pull Request
- 发送邮件到项目维护者
