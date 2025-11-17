"""
无人落叶清扫车系统 - 单元测试

测试落叶检测、路径规划和API功能
"""

import unittest
import numpy as np
import cv2
import tempfile
import os
from pathlib import Path
import sys

# 添加mask-server到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'mask-server'))

from routes.leaf_sweeper import detect_leaves, plan_sweep_path, PathPoint, SweepPath


class TestLeafDetection(unittest.TestCase):
    """测试落叶检测功能"""
    
    def setUp(self):
        """创建测试图像"""
        self.test_dir = tempfile.mkdtemp()
        
        # 创建一个测试图像：黄色背景 + 棕色落叶
        self.test_image_path = os.path.join(self.test_dir, 'test_leaves.jpg')
        
        # 创建640x480的图像
        img = np.ones((480, 640, 3), dtype=np.uint8) * 255  # 白色背景
        
        # 添加棕色"落叶" (HSV: H=15, S=200, V=150)
        # 需要转换回BGR
        for i in range(5):
            center_x = 100 + i * 100
            center_y = 100 + i * 50
            cv2.circle(img, (center_x, center_y), 30, (50, 120, 150), -1)  # 棕色
        
        cv2.imwrite(self.test_image_path, img)
    
    def tearDown(self):
        """清理测试文件"""
        if os.path.exists(self.test_image_path):
            os.remove(self.test_image_path)
        if os.path.exists(self.test_dir):
            os.rmdir(self.test_dir)
    
    def test_detect_leaves_basic(self):
        """测试基本的落叶检测"""
        result = detect_leaves(self.test_image_path)
        
        # 验证返回结构
        self.assertIn('leaf_count', result)
        self.assertIn('coverage_area', result)
        self.assertIn('image_size', result)
        
        # 验证数据类型
        self.assertIsInstance(result['leaf_count'], int)
        self.assertIsInstance(result['coverage_area'], float)
        self.assertGreaterEqual(result['leaf_count'], 0)
        self.assertGreaterEqual(result['coverage_area'], 0)
    
    def test_detect_leaves_image_not_found(self):
        """测试不存在的图像处理"""
        result = detect_leaves('/path/to/nonexistent/image.jpg')
        self.assertIn('error', result)
        self.assertEqual(result['leaf_count'], 0)
    
    def test_detect_leaves_image_size(self):
        """测试图像尺寸检测"""
        result = detect_leaves(self.test_image_path)
        self.assertEqual(result['image_size']['width'], 640)
        self.assertEqual(result['image_size']['height'], 480)


class TestPathPlanning(unittest.TestCase):
    """测试路径规划功能"""
    
    def test_plan_sweep_path_basic(self):
        """测试基本路径规划"""
        path = plan_sweep_path(640, 480)
        
        # 验证返回类型
        self.assertIsInstance(path, SweepPath)
        self.assertIsInstance(path.path, list)
        self.assertIsInstance(path.total_distance, float)
        self.assertIsInstance(path.estimated_time, float)
    
    def test_plan_sweep_path_points_exist(self):
        """测试路径点生成"""
        path = plan_sweep_path(640, 480)
        
        # 应该至少生成一些路径点
        self.assertGreater(len(path.path), 0)
    
    def test_plan_sweep_path_distance_positive(self):
        """测试路径距离为正数"""
        path = plan_sweep_path(640, 480)
        
        self.assertGreaterEqual(path.total_distance, 0)
        self.assertGreaterEqual(path.estimated_time, 0)
    
    def test_plan_sweep_path_points_validity(self):
        """测试路径点有效性"""
        path = plan_sweep_path(640, 480)
        
        for point in path.path:
            self.assertIsInstance(point, PathPoint)
            self.assertGreaterEqual(point.x, 0)
            self.assertGreaterEqual(point.y, 0)
            self.assertLessEqual(point.x, 640)
            self.assertLessEqual(point.y, 480)
    
    def test_plan_sweep_path_larger_area(self):
        """测试更大区域的路径规划"""
        path = plan_sweep_path(1000, 800)
        
        self.assertGreater(len(path.path), 0)
        self.assertGreater(path.total_distance, 0)
    
    def test_plan_sweep_path_small_area(self):
        """测试小区域的路径规划"""
        path = plan_sweep_path(100, 100)
        
        self.assertGreater(len(path.path), 0)


class TestDataModels(unittest.TestCase):
    """测试数据模型"""
    
    def test_sweep_path_model(self):
        """测试SweepPath数据模型"""
        path = SweepPath(
            path=[PathPoint(x=0.0, y=0.0), PathPoint(x=100.0, y=100.0)],
            total_distance=141.42,
            estimated_time=141.42
        )
        
        self.assertEqual(len(path.path), 2)
        self.assertEqual(path.path[0].x, 0.0)
        self.assertEqual(path.path[1].x, 100.0)
        self.assertAlmostEqual(path.total_distance, 141.42, places=1)
    
    def test_path_point_model(self):
        """测试PathPoint数据模型"""
        point = PathPoint(x=50.5, y=75.3)
        
        self.assertEqual(point.x, 50.5)
        self.assertEqual(point.y, 75.3)


class TestIntegration(unittest.TestCase):
    """集成测试"""
    
    def setUp(self):
        """设置测试环境"""
        self.test_dir = tempfile.mkdtemp()
        self.test_image_path = os.path.join(self.test_dir, 'test_integration.jpg')
        
        # 创建测试图像
        img = np.ones((480, 640, 3), dtype=np.uint8) * 200
        for i in range(3):
            cv2.circle(img, (150 + i * 150, 150 + i * 100), 25, (40, 110, 140), -1)
        cv2.imwrite(self.test_image_path, img)
    
    def tearDown(self):
        """清理测试环境"""
        if os.path.exists(self.test_image_path):
            os.remove(self.test_image_path)
        if os.path.exists(self.test_dir):
            os.rmdir(self.test_dir)
    
    def test_detection_and_planning_workflow(self):
        """测试检测和规划的完整工作流"""
        # 执行检测
        detection_result = detect_leaves(self.test_image_path)
        self.assertNotIn('error', detection_result)
        
        # 使用检测结果进行路径规划
        path = plan_sweep_path(
            detection_result['image_size']['width'],
            detection_result['image_size']['height']
        )
        
        # 验证结果
        self.assertGreater(len(path.path), 0)
        self.assertGreater(path.total_distance, 0)
        
        # 验证路径覆盖整个区域
        x_coords = [p.x for p in path.path]
        y_coords = [p.y for p in path.path]
        
        self.assertLess(min(x_coords), detection_result['image_size']['width'] / 2)
        self.assertGreater(max(x_coords), detection_result['image_size']['width'] / 2)


class TestPerformance(unittest.TestCase):
    """性能测试"""
    
    def setUp(self):
        """创建大型测试图像"""
        self.test_dir = tempfile.mkdtemp()
        self.large_image_path = os.path.join(self.test_dir, 'large_test.jpg')
        
        # 创建高分辨率图像
        img = np.ones((1080, 1920, 3), dtype=np.uint8) * 220
        for i in range(10):
            x = np.random.randint(100, 1800)
            y = np.random.randint(100, 980)
            cv2.circle(img, (x, y), np.random.randint(15, 40), (40, 110, 140), -1)
        cv2.imwrite(self.large_image_path, img)
    
    def tearDown(self):
        """清理测试文件"""
        if os.path.exists(self.large_image_path):
            os.remove(self.large_image_path)
        if os.path.exists(self.test_dir):
            os.rmdir(self.test_dir)
    
    def test_detection_performance(self):
        """测试大图像检测性能"""
        import time
        
        start_time = time.time()
        result = detect_leaves(self.large_image_path)
        elapsed_time = time.time() - start_time
        
        # 应该在合理的时间内完成 (< 5秒)
        self.assertLess(elapsed_time, 5.0)
        self.assertIn('leaf_count', result)
    
    def test_planning_performance(self):
        """测试大面积路径规划性能"""
        import time
        
        start_time = time.time()
        path = plan_sweep_path(1920, 1080)
        elapsed_time = time.time() - start_time
        
        # 应该在合理的时间内完成 (< 1秒)
        self.assertLess(elapsed_time, 1.0)
        self.assertGreater(len(path.path), 0)


def run_tests():
    """运行所有测试"""
    # 创建测试套件
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 添加测试类
    suite.addTests(loader.loadTestsFromTestCase(TestLeafDetection))
    suite.addTests(loader.loadTestsFromTestCase(TestPathPlanning))
    suite.addTests(loader.loadTestsFromTestCase(TestDataModels))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestPerformance))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
