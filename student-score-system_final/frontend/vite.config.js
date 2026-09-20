import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],

  server: {
    watch: {
      // 有些编辑器 / 工具保存文件时，会在同目录下先建一个临时目录
      // （形如 .App.vue.1234.abcd.tmpdir/App.vue.tmp），再替换掉原文件。
      // 这种临时文件经常处于「忙」状态，chokidar 去 watch 会抛 EBUSY，
      // 而 Vite 没有接住这个 error 事件，整个 dev server 会直接退出
      // （报错形如：Error: EBUSY: resource busy or locked, watch '...tmpdir/xxx.tmp'）。
      // 把临时文件排除在监听之外即可。
      ignored: path => /\.tmpdir([\\/]|$)|\.tmp$/i.test(path)
    }
  }
})
