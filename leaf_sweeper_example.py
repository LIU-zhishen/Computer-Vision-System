"""
无人落叶清扫车系统 - 使用示例

本脚本演示如何使用清扫车系统的各个API端点
"""

import requests
import json
import time
from typing import Dict, List


class LeafSweeperClient:
    """清扫车系统客户端"""
    
    def __init__(self, base_url: str = "http://localhost:8080"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def upload_map(self, image_path: str) -> Dict:
        """上传清扫区域地图"""
        url = f"{self.base_url}/sweeper/upload_map"
        with open(image_path, 'rb') as f:
            files = {'file': f}
            response = self.session.post(url, files=files)
        return response.json()
    
    def create_task(self, area_name: str, map_id: str) -> Dict:
        """创建清扫任务"""
        url = f"{self.base_url}/sweeper/create_task"
        params = {'area_name': area_name, 'map_id': map_id}
        response = self.session.post(url, params=params)
        return response.json()
    
    def get_tasks(self, status: str = None) -> Dict:
        """获取任务列表"""
        url = f"{self.base_url}/sweeper/tasks"
        params = {'status': status} if status else {}
        response = self.session.get(url, params=params)
        return response.json()
    
    def get_task(self, task_id: str) -> Dict:
        """获取任务详情"""
        url = f"{self.base_url}/sweeper/task/{task_id}"
        response = self.session.get(url)
        return response.json()
    
    def update_task_status(self, task_id: str, new_status: str) -> Dict:
        """更新任务状态"""
        url = f"{self.base_url}/sweeper/task/{task_id}/status"
        params = {'new_status': new_status}
        response = self.session.put(url, params=params)
        return response.json()
    
    def register_sweeper(self, sweeper_id: str) -> Dict:
        """注册清扫车"""
        url = f"{self.base_url}/sweeper/sweeper/register"
        params = {'sweeper_id': sweeper_id}
        response = self.session.post(url, params=params)
        return response.json()
    
    def get_sweeper_status(self, sweeper_id: str) -> Dict:
        """获取清扫车状态"""
        url = f"{self.base_url}/sweeper/sweeper/{sweeper_id}"
        response = self.session.get(url)
        return response.json()
    
    def get_all_sweepers(self) -> Dict:
        """获取所有清扫车"""
        url = f"{self.base_url}/sweeper/sweepers"
        response = self.session.get(url)
        return response.json()
    
    def update_sweeper_position(self, sweeper_id: str, x: float, y: float, battery: int = None) -> Dict:
        """更新清扫车位置"""
        url = f"{self.base_url}/sweeper/sweeper/{sweeper_id}/position"
        params = {'x': x, 'y': y}
        if battery is not None:
            params['battery'] = battery
        response = self.session.put(url, params=params)
        return response.json()
    
    def assign_task_to_sweeper(self, sweeper_id: str, task_id: str) -> Dict:
        """分配任务给清扫车"""
        url = f"{self.base_url}/sweeper/sweeper/{sweeper_id}/task"
        params = {'task_id': task_id}
        response = self.session.put(url, params=params)
        return response.json()
    
    def get_statistics(self) -> Dict:
        """获取统计数据"""
        url = f"{self.base_url}/sweeper/statistics"
        response = self.session.get(url)
        return response.json()


def example_workflow():
    """演示完整的工作流程"""
    
    print("=" * 60)
    print("无人落叶清扫车系统 - 完整工作流示例")
    print("=" * 60)
    
    client = LeafSweeperClient()
    
    # Step 1: 注册清扫车
    print("\n[Step 1] 注册清扫车...")
    sweeper_ids = ["SWEEPER_001", "SWEEPER_002"]
    for sweeper_id in sweeper_ids:
        result = client.register_sweeper(sweeper_id)
        print(f"✓ 已注册车辆: {sweeper_id}")
        print(f"  响应: {json.dumps(result, indent=2)}")
    
    # Step 2: 获取清扫车列表
    print("\n[Step 2] 获取所有清扫车...")
    sweepers = client.get_all_sweepers()
    print(f"✓ 已注册的清扫车: {sweepers['total']} 辆")
    for sweeper in sweepers['sweepers']:
        print(f"  - {sweeper['sweeper_id']}: {sweeper['status']} (电量: {sweeper['battery_level']}%)")
    
    # Step 3: 创建清扫任务（演示：如果有测试图像）
    print("\n[Step 3] 创建清扫任务...")
    # 注意: 这里需要一个真实的图像文件
    # 对于演示，我们创建一个虚拟任务
    print("  提示: 如果有真实的地图图像，可以执行以下步骤:")
    print("    result = client.upload_map('path/to/map.jpg')")
    print("    map_id = result['map_id']")
    print("    task = client.create_task('公园A区', map_id)")
    
    # Step 4: 模拟分配任务和更新位置
    print("\n[Step 4] 模拟清扫操作...")
    print("  为了演示，我们模拟清扫车的实时操作")
    
    # 更新SWEEPER_001的位置和电池
    print("\n  更新SWEEPER_001的位置和电池...")
    for i in range(3):
        x = i * 100
        y = i * 100
        battery = 100 - (i * 10)
        result = client.update_sweeper_position("SWEEPER_001", x, y, battery)
        print(f"  - 位置: ({x}, {y}), 电量: {battery}%")
        time.sleep(1)
    
    # Step 5: 获取统计数据
    print("\n[Step 5] 获取系统统计数据...")
    stats = client.get_statistics()
    print(f"✓ 任务统计:")
    print(f"  - 总任务数: {stats['tasks']['total']}")
    print(f"  - 已完成: {stats['tasks']['completed']}")
    print(f"  - 进行中: {stats['tasks']['in_progress']}")
    print(f"✓ 落叶统计:")
    print(f"  - 总检测数: {stats['leaves']['total_detected']}")
    print(f"  - 总覆盖面积: {stats['leaves']['total_coverage_area']}%")
    print(f"✓ 车辆统计:")
    print(f"  - 已注册: {stats['sweepers']['registered']}")
    print(f"  - 活跃: {stats['sweepers']['active']}")
    
    # Step 6: 检查车辆状态
    print("\n[Step 6] 检查清扫车状态...")
    for sweeper_id in sweeper_ids:
        status = client.get_sweeper_status(sweeper_id)
        print(f"✓ {sweeper_id}:")
        print(f"  - 状态: {status['status']}")
        print(f"  - 电量: {status['battery_level']}%")
        print(f"  - 位置: ({status['position']['x']}, {status['position']['y']})")
        print(f"  - 当前任务: {status['current_task'] or '无'}")


def example_leaf_detection():
    """演示落叶检测功能"""
    
    print("\n" + "=" * 60)
    print("落叶检测功能示例")
    print("=" * 60)
    
    client = LeafSweeperClient()
    
    print("\n要使用落叶检测功能，请准备一张包含落叶的区域图像。")
    print("\n示例代码:")
    print("""
    # 上传地图并进行落叶检测
    result = client.upload_map('path/to/leaf_area.jpg')
    
    # 获取检测结果
    detection = result['detection']
    print(f"检测到的落叶数量: {detection['leaf_count']}")
    print(f"覆盖面积百分比: {detection['coverage_area']}%")
    
    # 获取路径规划结果
    sweep_path = result['sweep_path']
    print(f"总清扫距离: {sweep_path['total_distance']}米")
    print(f"预计清扫时间: {sweep_path['estimated_time']}秒")
    print(f"路径点数: {len(sweep_path['path'])}")
    """)


def example_task_workflow():
    """演示任务管理工作流"""
    
    print("\n" + "=" * 60)
    print("任务管理工作流示例")
    print("=" * 60)
    
    print("\n完整的任务生命周期:")
    print("""
    1. 上传地图
       result = client.upload_map('map.jpg')
       map_id = result['map_id']
    
    2. 创建任务
       task = client.create_task('公园A区', map_id)
       task_id = task['task_id']
    
    3. 获取任务列表
       tasks = client.get_tasks()  # 获取所有任务
       tasks = client.get_tasks(status='pending')  # 按状态筛选
    
    4. 分配任务给清扫车
       client.assign_task_to_sweeper('SWEEPER_001', task_id)
    
    5. 更新任务状态
       client.update_task_status(task_id, 'in_progress')
       # ... 执行清扫 ...
       client.update_task_status(task_id, 'completed')
    
    6. 查询任务详情
       task = client.get_task(task_id)
    """)


if __name__ == '__main__':
    try:
        # 运行完整工作流示例
        example_workflow()
        
        # 显示其他示例
        example_leaf_detection()
        example_task_workflow()
        
        print("\n" + "=" * 60)
        print("✓ 示例执行完成")
        print("=" * 60)
        
    except ConnectionError:
        print("\n错误: 无法连接到后端服务")
        print("请确保后端服务正在运行: python mask-server/main.py")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
