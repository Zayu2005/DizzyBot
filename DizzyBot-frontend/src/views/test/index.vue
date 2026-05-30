<template>

              <Live2d></Live2d>

	
</template>



<script setup>
	import { getUserPdfUrlService,getUserWordUrlService } from '@/api/user/file';
	import { onMounted } from 'vue';
	import Live2d from '@/components/login/Live2D.vue'
	import pdf from 'vue-pdf'
	
	// onMounted(() => {
	// 	getUserPdfUrlService({}).then(res => {
	// 		console.log(res);
	// 	})
		
	// 	getUserWordUrlService({}).then(res => {
	// 		console.log(res);
	// 	})
	// })
	// const url = "https://oss-lischolar-useinpicturestorage-cn-beijing.oss-cn-beijing.aliyuncs.com/docs/user_pdf/pdf_docs/report_31d0e76699144c42b8af1a95c54edf15.pdf";
</script>


<style scoped>
	
</style>