"""
初始化数据库，为落叶清扫系统创建必要的表
"""
import pymysql
from datetime import datetime

def init_database():
    """初始化数据库表"""
    try:
        conn = pymysql.connect(
            host='localhost',
            user='root',
            password='password',
            database='mask'
        )
    except Exception as e:
        print(f"数据库连接失败: {e}")
        print("注意：如果数据库不可用，系统将使用内存存储")
        return False
    
    cursor = conn.cursor()
    
    try:
        # 创建清扫任务表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sweep_tasks (
                id INT AUTO_INCREMENT PRIMARY KEY,
                task_id VARCHAR(50) UNIQUE NOT NULL,
                area_name VARCHAR(100) NOT NULL,
                image_url VARCHAR(255),
                status VARCHAR(20) DEFAULT 'pending',
                leaf_count INT DEFAULT 0,
                coverage_area FLOAT DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP NULL,
                INDEX idx_status (status),
                INDEX idx_created (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')
        print("✓ 清扫任务表创建成功")
        
        # 创建清扫车表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sweeper_vehicles (
                id INT AUTO_INCREMENT PRIMARY KEY,
                sweeper_id VARCHAR(50) UNIQUE NOT NULL,
                status VARCHAR(20) DEFAULT 'idle',
                current_task VARCHAR(50),
                battery_level INT DEFAULT 100,
                position_x FLOAT DEFAULT 0,
                position_y FLOAT DEFAULT 0,
                last_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_status (status),
                INDEX idx_sweeper_id (sweeper_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')
        print("✓ 清扫车表创建成功")
        
        # 创建清扫统计表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sweep_statistics (
                id INT AUTO_INCREMENT PRIMARY KEY,
                date DATE NOT NULL,
                total_leaves INT DEFAULT 0,
                total_coverage FLOAT DEFAULT 0,
                total_tasks INT DEFAULT 0,
                completed_tasks INT DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE KEY unique_date (date),
                INDEX idx_date (date)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')
        print("✓ 清扫统计表创建成功")
        
        # 创建清扫路径表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sweep_paths (
                id INT AUTO_INCREMENT PRIMARY KEY,
                task_id VARCHAR(50) NOT NULL,
                path_data LONGTEXT NOT NULL,
                total_distance FLOAT DEFAULT 0,
                estimated_time FLOAT DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES sweep_tasks(task_id) ON DELETE CASCADE,
                INDEX idx_task_id (task_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')
        print("✓ 清扫路径表创建成功")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("\n✓ 数据库初始化成功！")
        return True
        
    except Exception as e:
        print(f"数据库表创建失败: {e}")
        conn.rollback()
        cursor.close()
        conn.close()
        return False


if __name__ == '__main__':
    print("开始初始化数据库...")
    init_database()
