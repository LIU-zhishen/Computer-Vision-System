import request from '@/utils/request'

// 上传清扫区域地图
export function uploadMap(file) {
  const formData = new FormData()
  formData.append('file', file)
  
  return request({
    url: '/sweeper/upload_map',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// 创建清扫任务
export function createTask(areaName, mapId) {
  return request({
    url: '/sweeper/create_task',
    method: 'post',
    params: {
      area_name: areaName,
      map_id: mapId
    }
  })
}

// 获取任务列表
export function getTaskList(status) {
  return request({
    url: '/sweeper/tasks',
    method: 'get',
    params: {
      status: status
    }
  })
}

// 获取任务详情
export function getTask(taskId) {
  return request({
    url: `/sweeper/task/${taskId}`,
    method: 'get'
  })
}

// 更新任务状态
export function updateTaskStatus(taskId, newStatus) {
  return request({
    url: `/sweeper/task/${taskId}/status`,
    method: 'put',
    params: {
      new_status: newStatus
    }
  })
}

// 注册清扫车
export function registerSweeper(sweeperId) {
  return request({
    url: '/sweeper/sweeper/register',
    method: 'post',
    params: {
      sweeper_id: sweeperId
    }
  })
}

// 获取清扫车状态
export function getSweeperStatus(sweeperId) {
  return request({
    url: `/sweeper/sweeper/${sweeperId}`,
    method: 'get'
  })
}

// 获取所有清扫车
export function getSweeperList() {
  return request({
    url: '/sweeper/sweepers',
    method: 'get'
  })
}

// 更新清扫车位置
export function updateSweeperPosition(sweeperId, x, y, battery) {
  return request({
    url: `/sweeper/sweeper/${sweeperId}/position`,
    method: 'put',
    params: {
      x: x,
      y: y,
      battery: battery
    }
  })
}

// 分配任务给清扫车
export function assignTaskToSweeper(sweeperId, taskId) {
  return request({
    url: `/sweeper/sweeper/${sweeperId}/task`,
    method: 'put',
    params: {
      task_id: taskId
    }
  })
}

// 获取统计数据
export function getStatistics() {
  return request({
    url: '/sweeper/statistics',
    method: 'get'
  })
}
