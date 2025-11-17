<template>
  <div class="container-photo">
    <div class="left-option">
      <el-form>
        <el-form-item label="模型选择">
          <el-select v-model="modules" placeholder="请选择合适的模型">
            <el-option label="yolov3-spp3(高准确度）" value="yolov3-spp3" />
            <el-option label="yolov3-tiny(高帧数)" value="yolov3-tiny" />
            <el-option label="mask-yolov5s" value="mask-yolov5s" />
            <el-option label="mask-yolov5m" value="mask-yolov5m" />
          </el-select>
        </el-form-item>
        <el-form-item style="margin-left:68px;">
          <el-button type="primary" style="width:200px;" @click="onSubmit">立即检测</el-button>
        </el-form-item>
        <el-form-item style="margin-left:68px;">
          <el-button style="width:200px;" @click="onReset">重新上传</el-button>
        </el-form-item>
      </el-form>
    </div>
    <div class="right-present">
      <el-upload
        ref="upload"
        class="upload-demo"
        drag
        multiple
        action="http://localhost:81/api/file/photo"
        :limit="6"
        :file-list="fileList"
        :on-success="handleSuccess"
        :on-remove="handleRemove"
        :on-exceed="handleExceed"
      >
        <i class="el-icon-upload" />
        <div class="el-upload__text">请将图片拖到此处，或<em>点击上传</em></div>
        <div slot="tip" class="el-upload__tip">最多上传6张图片，用于六面扫描检测</div>
      </el-upload>
      <div v-if="resultUrls.length" class="result-container">
        <div v-for="(url, index) in resultUrls" :key="index" class="result-item">
          <img :src="url" alt="检测结果">
          <span class="result-index">第{{ index + 1 }}面</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      modules: '',
      fileList: [],
      imageNames: [],
      uploadNameMap: {},
      resultUrls: []
    }
  },
  methods: {
    onSubmit() {
      if (!this.modules) {
        this.$message.warning('请选择合适的模型')
        return
      }
      if (this.imageNames.length !== 6) {
        this.$message.warning('请上传6张图片进行检测')
        return
      }
      const loading = this.$loading({
        lock: true,
        text: '检测中...',
        spinner: 'el-icon-loading',
        background: 'rgba(0, 0, 0, 0.7)'
      })
      this.req({
        url: '/file/checkSixPhoto',
        method: 'get',
        params: {
          model: this.modules,
          imageNames: this.imageNames.join(',')
        }
      }).then(res => {
        const data = res.data || {}
        this.resultUrls = data.imageUrls || []
        loading.close()
      }).catch(() => {
        this.$message.error('检测失败，请稍后重试')
        loading.close()
      })
    },
    onReset() {
      if (this.$refs.upload) {
        this.$refs.upload.clearFiles()
      }
      this.uploadNameMap = {}
      this.fileList = []
      this.imageNames = []
      this.resultUrls = []
    },
    handleSuccess(res, file, fileList) {
      this.$set(this.uploadNameMap, file.uid, res.imageName)
      this.updateImageNames(fileList)
      this.resultUrls = []
    },
    handleRemove(file, fileList) {
      if (this.uploadNameMap[file.uid]) {
        this.$delete(this.uploadNameMap, file.uid)
      }
      this.updateImageNames(fileList)
      this.resultUrls = []
    },
    handleExceed() {
      this.$message.warning('最多只能上传6张图片')
    },
    updateImageNames(fileList) {
      this.fileList = fileList
      this.imageNames = fileList
        .map(item => this.uploadNameMap[item.uid])
        .filter(name => !!name)
    }
  }
}
</script>

<style>
.container-photo {
  display: flex;
  flex-direction: row;
  height: 80vh;
  margin: 30px;
}

.left-option {
  display: flex;
  flex-direction: column;
  justify-content: center;
  flex: 1;
}

.right-present {
  flex: 2;
  border: dotted #000000;
  border-radius: 20px;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  align-items: center;
  padding: 20px;
  overflow-y: auto;
}

.result-container {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  width: 100%;
  margin-top: 30px;
}

.result-item {
  width: 200px;
  margin: 10px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.result-item img {
  width: 100%;
  height: 160px;
  object-fit: contain;
  border: 1px solid #e5e5e5;
  border-radius: 8px;
}

.result-index {
  margin-top: 8px;
}
</style>
