import request from 'request';
import fs from 'fs';
import { fileURLToPath } from 'url';
import { dirname } from 'path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

function processPOSTRequest(appkeyValue, tokenValue, textValue, audioSaveFile, formatValue, sampleRateValue) {
    var url = 'https://nls-gateway-cn-shanghai.aliyuncs.com/stream/v1/tts';
    /**
     * 请求参数，以JSON格式字符串填入HTTPS POST请求的Body中。
    */
    var task = {
        appkey : appkeyValue,
        token : tokenValue,
        text : textValue,
        format : formatValue,
        sample_rate : sampleRateValue,
        // voice 发音人，可选，默认是xiaoyun。
        voice : 'zhixiaobai',
        // volume 音量，范围是0~100，可选，默认50。
        // volume : 50,
        // speech_rate 语速，范围是-500~500，可选，默认是0。
        // speech_rate : 0,
        // pitch_rate 语调，范围是-500~500，可选，默认是0。
        // pitch_rate : 0
    };
    var bodyContent = JSON.stringify(task);
    console.log('The POST request body content: ' + bodyContent);
    /**
     * 设置HTTPS POST请求头部。
     */
    var httpHeaders = {
        'Content-type' : 'application/json'
    }
    /**
     * 设置HTTPS POST请求。
     * encoding必须设置为null，HTTPS响应的Body为二进制Buffer类型。
     */
    var options = {
        url: url,
        method: 'POST',
        headers: httpHeaders,
        body: bodyContent,
        encoding: null
    };
    request(options, function (error, response, body) {
        /**
         * 处理服务端的响应。
         */
        if (error != null) {
            console.log(error);
        }
        else {
            var contentType = response.headers['content-type'];
            if (contentType === undefined || contentType != 'audio/mpeg') {
                console.log(body.toString());
                console.log('The POST request failed!');
            }
            else {
                fs.writeFileSync(audioSaveFile, body);
                console.log('The POST request is succeed!');
            }
        }
    });
}

// 使用示例
const appkey = 'MXERJ0XzJCdD7NLu';
const token = 'dbe5b74fe47d4d9990ad2cbc96605af2';
const text = ' 嗯哦说到电视剧的话不得不提的就是甄缳，甄嬛上的时候应该是我高三的时候，哇那个时候我真是简直还蛮喜欢这部剧的，我在高考的那两天哦我高考那两天都在看甄缳';
const textUrlEncode = encodeURIComponent(text)
                    .replace(/[!'()*]/g, function(c) {
                        return '%' + c.charCodeAt(0).toString(16);
                    });
console.log(textUrlEncode);
const audioSaveFile = 'syAudio.wav';
const format = 'wav';
const sampleRate = 48000;

// 导出函数供其他模块使用
export { processGETRequest, processPOSTRequest };

// 如果直接运行此文件，执行示例
if (process.argv[1] === fileURLToPath(import.meta.url)) {
    // processGETRequest(appkey, token, textUrlEncode, audioSaveFile, format, sampleRate);
    processPOSTRequest(appkey, token, text, audioSaveFile, format, sampleRate);
}