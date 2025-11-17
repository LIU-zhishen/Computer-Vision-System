import os
import json
import random
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import List, Dict, Optional

import cv2
import numpy as np
from fastapi import APIRouter, File, UploadFile, Query
from pydantic import BaseModel

leaf_sweeper_router = APIRouter()


class SweepTask(BaseModel):
    task_id: str
    area_name: str
    image_url: Optional[str] = None
    status: str
    leaf_count: int
    coverage_area: float
    created_at: str
    completed_at: Optional[str] = None


class SweeperStatus(BaseModel):
    sweeper_id: str
    status: str
    current_task: Optional[str] = None
    battery_level: int
    position: Dict[str, float]
    last_update: str


class PathPoint(BaseModel):
    x: float
    y: float


class SweepPath(BaseModel):
    path: List[PathPoint]
    total_distance: float
    estimated_time: float


SWEEP_TASKS = {}
SWEEPER_VEHICLES = {}


def detect_leaves(image_path: str) -> Dict:
    """
    使用OpenCV进行简单的落叶检测
    基于颜色和纹理特征识别落叶
    """
    if not os.path.exists(image_path):
        return {"error": "Image file not found", "leaf_count": 0}
    
    img = cv2.imread(image_path)
    if img is None:
        return {"error": "Failed to read image", "leaf_count": 0}
    
    # 转换到HSV颜色空间
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
    # 定义落叶的颜色范围 (黄色、棕色、红色调)
    lower_brown = np.array([10, 50, 50])
    upper_brown = np.array([25, 255, 255])
    
    lower_red = np.array([0, 50, 50])
    upper_red = np.array([10, 255, 255])
    
    lower_red_high = np.array([170, 50, 50])
    upper_red_high = np.array([180, 255, 255])
    
    # 创建掩码
    mask1 = cv2.inRange(hsv, lower_brown, upper_brown)
    mask2 = cv2.inRange(hsv, lower_red, upper_red)
    mask3 = cv2.inRange(hsv, lower_red_high, upper_red_high)
    
    combined_mask = mask1 | mask2 | mask3
    
    # 形态学操作
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_OPEN, kernel, iterations=2)
    combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    
    # 轮廓检测
    contours, _ = cv2.findContours(combined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # 过滤小轮廓和大轮廓
    valid_contours = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if 50 < area < 10000:
            valid_contours.append(contour)
    
    leaf_count = len(valid_contours)
    
    # 计算覆盖率
    height, width = img.shape[:2]
    total_pixels = height * width
    leaf_pixels = cv2.countNonZero(combined_mask)
    coverage_area = (leaf_pixels / total_pixels) * 100
    
    return {
        "leaf_count": leaf_count,
        "coverage_area": round(coverage_area, 2),
        "image_size": {"width": width, "height": height}
    }


def plan_sweep_path(image_width: int, image_height: int, 
                   leaf_positions: Optional[List[Dict]] = None) -> SweepPath:
    """
    规划清扫路径 - 使用网格覆盖算法
    确保清扫车能覆盖整个区域
    """
    # 网格大小（米）
    grid_size = 2.0
    
    # 生成网格覆盖路径
    path_points = []
    for y in range(0, image_height, int(grid_size * 10)):
        if len(path_points) % 2 == 0:
            # 从左到右
            for x in range(0, image_width, int(grid_size * 10)):
                path_points.append(PathPoint(x=x, y=y))
        else:
            # 从右到左
            for x in range(image_width, 0, -int(grid_size * 10)):
                path_points.append(PathPoint(x=x, y=y))
    
    # 计算总距离
    total_distance = 0.0
    for i in range(1, len(path_points)):
        dx = path_points[i].x - path_points[i-1].x
        dy = path_points[i].y - path_points[i-1].y
        total_distance += (dx**2 + dy**2)**0.5
    
    # 估算时间 (假设速度为1米/秒)
    estimated_time = total_distance / 1.0
    
    return SweepPath(
        path=path_points,
        total_distance=round(total_distance, 2),
        estimated_time=round(estimated_time, 2)
    )


@leaf_sweeper_router.post("/upload_map", summary="上传清扫区域地图")
async def upload_map(file: UploadFile = File(...)):
    """
    上传清扫区域的地图图像
    返回识别结果和清扫路径
    """
    save_dir = "output"
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
    
    try:
        suffix = Path(file.filename).suffix
        with NamedTemporaryFile(delete=False, suffix=suffix, dir=save_dir) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_file_path = tmp.name
            tmp_file_name = Path(tmp.name).name
    finally:
        file.file.close()
    
    # 检测落叶
    detection_result = detect_leaves(tmp_file_path)
    
    # 规划清扫路径
    if "error" not in detection_result:
        img = cv2.imread(tmp_file_path)
        height, width = img.shape[:2]
        sweep_path = plan_sweep_path(width, height)
    else:
        sweep_path = SweepPath(path=[], total_distance=0.0, estimated_time=0.0)
    
    return {
        "map_id": tmp_file_name,
        "detection": detection_result,
        "sweep_path": sweep_path,
        "map_url": f"/output/{tmp_file_name}"
    }


@leaf_sweeper_router.post("/create_task", summary="创建清扫任务")
async def create_sweep_task(
    area_name: str = Query(...),
    map_id: str = Query(...)
):
    """
    创建一个新的清扫任务
    """
    task_id = f"TASK_{datetime.now().strftime('%Y%m%d%H%M%S')}_{random.randint(1000, 9999)}"
    
    task = SweepTask(
        task_id=task_id,
        area_name=area_name,
        image_url=f"/output/{map_id}",
        status="pending",
        leaf_count=0,
        coverage_area=0.0,
        created_at=datetime.now().isoformat()
    )
    
    SWEEP_TASKS[task_id] = task.dict()
    
    return {
        "task_id": task_id,
        "status": "created",
        "message": f"Sweep task {task_id} created successfully"
    }


@leaf_sweeper_router.get("/task/{task_id}", summary="获取任务详情")
async def get_task(task_id: str):
    """
    获取指定任务的详情
    """
    if task_id not in SWEEP_TASKS:
        return {"error": f"Task {task_id} not found"}
    
    return SWEEP_TASKS[task_id]


@leaf_sweeper_router.get("/tasks", summary="列出所有任务")
async def list_tasks(status: Optional[str] = None):
    """
    列出所有清扫任务，可按状态过滤
    """
    tasks = list(SWEEP_TASKS.values())
    
    if status:
        tasks = [t for t in tasks if t.get("status") == status]
    
    return {"tasks": tasks, "total": len(tasks)}


@leaf_sweeper_router.put("/task/{task_id}/status", summary="更新任务状态")
async def update_task_status(task_id: str, new_status: str = Query(...)):
    """
    更新任务状态
    可能的状态: pending, in_progress, completed, failed
    """
    if task_id not in SWEEP_TASKS:
        return {"error": f"Task {task_id} not found"}
    
    task = SWEEP_TASKS[task_id]
    task["status"] = new_status
    
    if new_status == "completed":
        task["completed_at"] = datetime.now().isoformat()
    
    return {"task_id": task_id, "status": new_status, "message": "Task status updated"}


@leaf_sweeper_router.post("/sweeper/register", summary="注册清扫车")
async def register_sweeper(sweeper_id: str = Query(...)):
    """
    注册一个新的清扫车车辆
    """
    if sweeper_id in SWEEPER_VEHICLES:
        return {"error": f"Sweeper {sweeper_id} already registered"}
    
    sweeper = SweeperStatus(
        sweeper_id=sweeper_id,
        status="idle",
        current_task=None,
        battery_level=100,
        position={"x": 0.0, "y": 0.0},
        last_update=datetime.now().isoformat()
    )
    
    SWEEPER_VEHICLES[sweeper_id] = sweeper.dict()
    
    return {
        "sweeper_id": sweeper_id,
        "status": "registered",
        "message": f"Sweeper {sweeper_id} registered successfully"
    }


@leaf_sweeper_router.get("/sweeper/{sweeper_id}", summary="获取清扫车状态")
async def get_sweeper_status(sweeper_id: str):
    """
    获取清扫车的实时状态
    """
    if sweeper_id not in SWEEPER_VEHICLES:
        return {"error": f"Sweeper {sweeper_id} not found"}
    
    return SWEEPER_VEHICLES[sweeper_id]


@leaf_sweeper_router.put("/sweeper/{sweeper_id}/position", summary="更新清扫车位置")
async def update_sweeper_position(
    sweeper_id: str,
    x: float = Query(...),
    y: float = Query(...),
    battery: Optional[int] = None
):
    """
    更新清扫车的位置和电池状态
    """
    if sweeper_id not in SWEEPER_VEHICLES:
        return {"error": f"Sweeper {sweeper_id} not found"}
    
    sweeper = SWEEPER_VEHICLES[sweeper_id]
    sweeper["position"] = {"x": x, "y": y}
    sweeper["last_update"] = datetime.now().isoformat()
    
    if battery is not None:
        sweeper["battery_level"] = battery
    
    return {
        "sweeper_id": sweeper_id,
        "position": {"x": x, "y": y},
        "battery_level": sweeper["battery_level"],
        "message": "Position updated"
    }


@leaf_sweeper_router.put("/sweeper/{sweeper_id}/task", summary="分配任务给清扫车")
async def assign_task_to_sweeper(
    sweeper_id: str,
    task_id: str = Query(...)
):
    """
    将清扫任务分配给特定的清扫车
    """
    if sweeper_id not in SWEEPER_VEHICLES:
        return {"error": f"Sweeper {sweeper_id} not found"}
    
    if task_id not in SWEEP_TASKS:
        return {"error": f"Task {task_id} not found"}
    
    sweeper = SWEEPER_VEHICLES[sweeper_id]
    sweeper["current_task"] = task_id
    sweeper["status"] = "working"
    
    task = SWEEP_TASKS[task_id]
    task["status"] = "in_progress"
    
    return {
        "sweeper_id": sweeper_id,
        "task_id": task_id,
        "message": "Task assigned successfully"
    }


@leaf_sweeper_router.get("/statistics", summary="获取清扫统计数据")
async def get_statistics():
    """
    获取清扫系统的统计数据
    """
    total_tasks = len(SWEEP_TASKS)
    completed_tasks = sum(1 for t in SWEEP_TASKS.values() if t.get("status") == "completed")
    in_progress_tasks = sum(1 for t in SWEEP_TASKS.values() if t.get("status") == "in_progress")
    
    total_leaves = sum(t.get("leaf_count", 0) for t in SWEEP_TASKS.values())
    total_coverage = sum(t.get("coverage_area", 0) for t in SWEEP_TASKS.values())
    
    registered_sweepers = len(SWEEPER_VEHICLES)
    active_sweepers = sum(1 for s in SWEEPER_VEHICLES.values() if s.get("status") == "working")
    
    return {
        "tasks": {
            "total": total_tasks,
            "completed": completed_tasks,
            "in_progress": in_progress_tasks
        },
        "leaves": {
            "total_detected": total_leaves,
            "total_coverage_area": round(total_coverage, 2)
        },
        "sweepers": {
            "registered": registered_sweepers,
            "active": active_sweepers
        }
    }


@leaf_sweeper_router.get("/sweepers", summary="列出所有清扫车")
async def list_sweepers():
    """
    列出所有注册的清扫车
    """
    sweepers = list(SWEEPER_VEHICLES.values())
    return {"sweepers": sweepers, "total": len(sweepers)}
