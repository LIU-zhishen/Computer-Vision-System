<template>
	<view>
		<cu-custom bgColor="bg-gradual-blue" :isBack="true"><block slot="backText">返回</block><block slot="content">六面扫描检测</block></cu-custom>
		<view class="content">
			<view class="tips">请选择六张图片，系统将对六个面进行识别</view>
			<view class="grid">
				<view v-for="index in 6" :key="index" class="grid-item" @click="previewImage(index - 1)">
					<image v-if="resultUrls[index - 1]" :src="resultUrls[index - 1]" mode="aspectFit"></image>
					<image v-else-if="originalUrls[index - 1]" :src="originalUrls[index - 1]" mode="aspectFit"></image>
					<text v-else class="placeholder">第{{ index }}面</text>
					<text class="grid-label">第{{ index }}面</text>
				</view>
			</view>
			<button class="cu-btn round bg-cyan lg picker-btn" :loading="uploading" @click="uploadSixImages">{{ uploading ? '处理中...' : '上传六面并检测' }}</button>
		</view>
	</view>
</template>

<script>
	export default {
		data() {
			return {
				uploading: false,
				imageNames: [],
				originalUrls: new Array(6).fill(''),
				resultUrls: new Array(6).fill('')
			}
		},
		methods: {
			uploadSixImages() {
				if (this.uploading) {
					return
				}
				uni.chooseImage({
					count: 6,
					success: (chooseImageRes) => {
						const tempFilePaths = chooseImageRes.tempFilePaths.slice(0, 6)
						if (tempFilePaths.length < 6) {
							uni.showToast({
								icon: 'none',
								title: '请一次选择6张图片'
							})
							return
						}
						this.uploading = true
						this.resetData()
						uni.showLoading({
							title: '上传中...'
						})
						const uploadTasks = tempFilePaths.map((filePath, index) => this.uploadSingle(filePath, index))
						Promise.all(uploadTasks).then(results => {
							const sorted = results.sort((a, b) => a.index - b.index)
							const names = []
							const originals = new Array(6).fill('')
							sorted.forEach((item, idx) => {
								names[idx] = item.imageName
								originals[idx] = item.originalUrl
							})
							this.imageNames = names
							this.originalUrls = originals
							uni.hideLoading()
							this.runDetection()
						}).catch(() => {
							uni.hideLoading()
							this.uploading = false
							uni.showToast({
								icon: 'none',
								title: '图片上传失败，请重试'
							})
						})
					}
				})
			},
			resetData() {
				this.imageNames = []
				this.originalUrls = new Array(6).fill('')
				this.resultUrls = new Array(6).fill('')
			},
			uploadSingle(filePath, index) {
				return new Promise((resolve, reject) => {
					uni.uploadFile({
						url: `${this.ServerUrl}/file/photo`,
						filePath,
						name: 'file',
						success: (uploadRes) => {
							try {
								const data = JSON.parse(uploadRes.data)
								resolve({
									index,
									imageName: data.imageName,
									originalUrl: `${this.ServerUrl}${data.appImgUrl}`
								})
							} catch (error) {
								reject(error)
							}
						},
						fail: (err) => {
							reject(err)
						}
					})
				})
			},
			runDetection() {
				if (this.imageNames.length !== 6) {
					this.uploading = false
					return
				}
				uni.showLoading({
					title: '检测中...'
				})
				uni.request({
					url: `${this.ServerUrl}/file/checkSixPhoto`,
					method: 'GET',
					data: {
						model: 'mask-yolov5s',
						imageNames: this.imageNames.join(',')
					},
					success: (res) => {
						const data = res.data || {}
						const urls = data.appImgUrls || []
						const results = new Array(6).fill('')
						urls.forEach((url, idx) => {
							if (idx < results.length) {
								results[idx] = `${this.ServerUrl}${url}`
							}
						})
						this.resultUrls = results
						uni.showToast({
							title: '检测完成',
							icon: 'success'
						})
					},
					fail: () => {
						uni.showToast({
							icon: 'none',
							title: '检测失败，请稍后重试'
						})
					},
					complete: () => {
						uni.hideLoading()
						this.uploading = false
					}
				})
			},
			previewImage(index) {
				const urls = this.resultUrls.some(url => url) ? this.resultUrls : this.originalUrls
				const target = urls[index]
				if (!target) {
					return
				}
				uni.previewImage({
					urls: urls.filter(url => !!url),
					current: target
				})
			}
		}
	}
</script>

<style>
page{
	background-color: #FFFFFF;
}

.content{
	margin-top: 60upx;
	display: flex;
	flex-direction: column;
	align-items: center;
	padding-bottom: 80upx;
}

.tips{
	font-size: 28upx;
	color: #666666;
	margin-bottom: 30upx;
}

.grid{
	width: 720upx;
	display: flex;
	flex-wrap: wrap;
	justify-content: space-between;
}

.grid-item{
	width: 340upx;
	height: 320upx;
	border: dashed #CCCCCC;
	border-radius: 20upx;
	margin-bottom: 30upx;
	display: flex;
	flex-direction: column;
	justify-content: center;
	align-items: center;
	background-color: #FFFFFF;
	box-shadow: 0 10upx 30upx rgba(0,0,0,0.05);
}

.grid-item image{
	width: 300upx;
	height: 220upx;
	border-radius: 12upx;
}

.grid-label{
	margin-top: 10upx;
	font-size: 26upx;
	color: #333333;
}

.placeholder{
	font-size: 28upx;
	color: #999999;
}

.picker-btn{
	margin-top: 40upx;
	width: 600upx;
	background: #00B4DB;
	background: -webkit-linear-gradient(to right, #0083B0, #00B4DB);
	background: linear-gradient(to right, #0083B0, #00B4DB);
}
</style>
