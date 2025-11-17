<template>
  <div class="sweeper-container">
    <el-row :gutter="20">
      <el-col :xs="24" :sm="24" :md="12" :lg="6">
        <div class="stat-card">
          <div class="stat-value">{{ (statistics.tasks && statistics.tasks.total) || 0 }}</div>
          <div class="stat-label">总任务数</div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="24" :md="12" :lg="6">
        <div class="stat-card">
          <div class="stat-value" style="color: #67c23a">{{ (statistics.tasks && statistics.tasks.completed) || 0 }}</div>
          <div class="stat-label">已完成</div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="24" :md="12" :lg="6">
        <div class="stat-card">
          <div class="stat-value" style="color: #e6a23c">{{ (statistics.sweepers && statistics.sweepers.active) || 0 }}</div>
          <div class="stat-label">活跃车辆</div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="24" :md="12" :lg="6">
        <div class="stat-card">
          <div class="stat-value" style="color: #9b59b6">{{ (statistics.leaves && statistics.leaves.total_detected) || 0 }}</div>
          <div class="stat-label">检测落叶</div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :xs="24" :sm="24" :md="12" :lg="16">
        <el-card class="box-card">
          <div slot="header" class="clearfix">
            <span>清扫任务管理</span>
            <el-button
              style="float: right; padding: 3px 0"
              type="text"
              @click="showTaskDialog = true"
            >新建任务</el-button>
          </div>

          <el-table :data="tasks" stripe style="width: 100%">
            <el-table-column prop="task_id" label="任务ID" width="150"></el-table-column>
            <el-table-column prop="area_name" label="区域名称"></el-table-column>
            <el-table-column prop="leaf_count" label="落叶数量" width="100"></el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template slot-scope="scope">
                <el-tag :type="getStatusType(scope.row.status)">{{ scope.row.status }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150">
              <template slot-scope="scope">
                <el-button type="text" size="small" @click="viewTask(scope.row)">详情</el-button>
                <el-button type="text" size="small" @click="deleteTask(scope.row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :xs="24" :sm="24" :md="12" :lg="8">
        <el-card class="box-card">
          <div slot="header" class="clearfix">
            <span>清扫车辆状态</span>
            <el-button
              style="float: right; padding: 3px 0"
              type="text"
              @click="showSweeperDialog = true"
            >注册车辆</el-button>
          </div>

          <div v-for="sweeper in sweepers" :key="sweeper.sweeper_id" class="sweeper-item">
            <div class="sweeper-header">
              <span class="sweeper-id">{{ sweeper.sweeper_id }}</span>
              <el-tag :type="getSweeperStatusType(sweeper.status)">{{ sweeper.status }}</el-tag>
            </div>
            <div class="sweeper-info">
              <div class="info-item">电量: {{ sweeper.battery_level }}%</div>
              <div class="info-item">任务: {{ sweeper.current_task || '无' }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 新建任务对话框 -->
    <el-dialog title="新建清扫任务" :visible.sync="showTaskDialog" width="50%">
      <el-form ref="taskForm" :model="newTask" label-width="100px">
        <el-form-item label="区域名称">
          <el-input v-model="newTask.areaName" placeholder="请输入区域名称"></el-input>
        </el-form-item>
        <el-form-item label="上传地图">
          <el-upload
            drag
            action="/sweeper/upload_map"
            :on-success="handleMapUpload"
            multiple
            accept="image/*"
          >
            <i class="el-icon-upload"></i>
            <div class="el-upload__text">将文件拖到此处，或<em>点击上传</em></div>
          </el-upload>
        </el-form-item>
      </el-form>
      <span slot="footer" class="dialog-footer">
        <el-button @click="showTaskDialog = false">取 消</el-button>
        <el-button type="primary" @click="createNewTask">确 定</el-button>
      </span>
    </el-dialog>

    <!-- 注册车辆对话框 -->
    <el-dialog title="注册清扫车" :visible.sync="showSweeperDialog" width="50%">
      <el-form ref="sweeperForm" :model="newSweeper" label-width="100px">
        <el-form-item label="车辆ID">
          <el-input v-model="newSweeper.id" placeholder="请输入车辆ID"></el-input>
        </el-form-item>
      </el-form>
      <span slot="footer" class="dialog-footer">
        <el-button @click="showSweeperDialog = false">取 消</el-button>
        <el-button type="primary" @click="registerNewSweeper">确 定</el-button>
      </span>
    </el-dialog>

    <!-- 任务详情对话框 -->
    <el-dialog title="任务详情" :visible.sync="showTaskDetailDialog" width="60%">
      <div v-if="selectedTask" class="task-detail">
        <div class="detail-section">
          <h4>基本信息</h4>
          <p><strong>任务ID:</strong> {{ selectedTask.task_id }}</p>
          <p><strong>区域名称:</strong> {{ selectedTask.area_name }}</p>
          <p><strong>创建时间:</strong> {{ selectedTask.created_at }}</p>
        </div>
        <div class="detail-section">
          <h4>检测结果</h4>
          <p><strong>落叶数量:</strong> {{ selectedTask.leaf_count }}</p>
          <p><strong>覆盖面积:</strong> {{ selectedTask.coverage_area }}%</p>
        </div>
        <div class="detail-section">
          <h4>任务状态</h4>
          <el-select v-model="selectedTask.status" @change="updateStatus">
            <el-option label="待处理" value="pending"></el-option>
            <el-option label="进行中" value="in_progress"></el-option>
            <el-option label="已完成" value="completed"></el-option>
            <el-option label="失败" value="failed"></el-option>
          </el-select>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import {
  getTaskList,
  getSweeperList,
  createTask,
  registerSweeper,
  updateTaskStatus,
  getStatistics,
  uploadMap
} from '@/api/leaf_sweeper'

export default {
  name: 'LeafSweeper',
  data() {
    return {
      tasks: [],
      sweepers: [],
      statistics: {},
      showTaskDialog: false,
      showSweeperDialog: false,
      showTaskDetailDialog: false,
      newTask: {
        areaName: '',
        mapId: ''
      },
      newSweeper: {
        id: ''
      },
      selectedTask: null,
      uploadedMapId: ''
    }
  },
  mounted() {
    this.loadData()
    // 定时刷新数据
    setInterval(() => {
      this.loadData()
    }, 5000)
  },
  methods: {
    loadData() {
      this.fetchTasks()
      this.fetchSweepers()
      this.fetchStatistics()
    },
    fetchTasks() {
      getTaskList().then(response => {
        this.tasks = response.data.tasks || []
      }).catch(error => {
        this.$message.error('加载任务列表失败')
      })
    },
    fetchSweepers() {
      getSweeperList().then(response => {
        this.sweepers = response.data.sweepers || []
      }).catch(error => {
        this.$message.error('加载车辆列表失败')
      })
    },
    fetchStatistics() {
      getStatistics().then(response => {
        this.statistics = response.data
      }).catch(error => {
        this.$message.error('加载统计数据失败')
      })
    },
    handleMapUpload(response) {
      if (response.map_id) {
        this.uploadedMapId = response.map_id
        this.$message.success('地图上传成功')
      }
    },
    createNewTask() {
      if (!this.newTask.areaName || !this.uploadedMapId) {
        this.$message.error('请填写所有必要信息')
        return
      }
      createTask(this.newTask.areaName, this.uploadedMapId).then(response => {
        this.$message.success('任务创建成功')
        this.showTaskDialog = false
        this.newTask = { areaName: '', mapId: '' }
        this.uploadedMapId = ''
        this.loadData()
      }).catch(error => {
        this.$message.error('任务创建失败')
      })
    },
    registerNewSweeper() {
      if (!this.newSweeper.id) {
        this.$message.error('请输入车辆ID')
        return
      }
      registerSweeper(this.newSweeper.id).then(response => {
        this.$message.success('车辆注册成功')
        this.showSweeperDialog = false
        this.newSweeper = { id: '' }
        this.loadData()
      }).catch(error => {
        this.$message.error('车辆注册失败')
      })
    },
    viewTask(task) {
      this.selectedTask = JSON.parse(JSON.stringify(task))
      this.showTaskDetailDialog = true
    },
    deleteTask(task) {
      this.$confirm('确定要删除该任务吗?', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        this.$message.success('删除成功')
        this.loadData()
      }).catch(() => {})
    },
    updateStatus() {
      if (this.selectedTask) {
        updateTaskStatus(this.selectedTask.task_id, this.selectedTask.status).then(() => {
          this.$message.success('状态更新成功')
          this.loadData()
        }).catch(() => {
          this.$message.error('状态更新失败')
        })
      }
    },
    getStatusType(status) {
      const typeMap = {
        'pending': 'info',
        'in_progress': 'warning',
        'completed': 'success',
        'failed': 'danger'
      }
      return typeMap[status] || 'info'
    },
    getSweeperStatusType(status) {
      const typeMap = {
        'idle': 'success',
        'working': 'warning',
        'charging': 'info',
        'error': 'danger'
      }
      return typeMap[status] || 'info'
    }
  }
}
</script>

<style scoped>
.sweeper-container {
  padding: 20px;
}

.stat-card {
  background: #fff;
  padding: 20px;
  border-radius: 4px;
  text-align: center;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #409eff;
  margin-bottom: 10px;
}

.stat-label {
  font-size: 14px;
  color: #606266;
}

.box-card {
  margin-bottom: 20px;
}

.sweeper-item {
  padding: 15px;
  border-bottom: 1px solid #ebeef5;
  margin-bottom: 10px;
}

.sweeper-item:last-child {
  border-bottom: none;
}

.sweeper-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.sweeper-id {
  font-weight: bold;
  font-size: 16px;
}

.sweeper-info {
  font-size: 12px;
  color: #909399;
}

.info-item {
  margin-top: 5px;
}

.task-detail {
  padding: 20px;
}

.detail-section {
  margin-bottom: 20px;
}

.detail-section h4 {
  margin-top: 0;
  margin-bottom: 10px;
  color: #333;
}

.detail-section p {
  margin: 8px 0;
  line-height: 1.8;
}
</style>
