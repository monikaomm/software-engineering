// ========================
// 通用请求方法
// ------------------------------------------------------------
// 为什么不用 fetch：
//   mockjs 拦截的是 XMLHttpRequest，fetch 发的请求它拦不到，
//   所以这里沿用第一次作业登录页的写法，用 XHR 包一层 Promise。
// ========================

export function request({ url, method = 'GET', data = null }) {

  return new Promise((resolve, reject) => {

    const xhr = new XMLHttpRequest()

    xhr.open(method.toUpperCase(), url)

    if (data !== null) {
      xhr.setRequestHeader('Content-Type', 'application/json;charset=UTF-8')
    }

    xhr.onreadystatechange = () => {

      if (xhr.readyState !== 4) {
        return
      }

      if (xhr.status >= 200 && xhr.status < 300) {

        try {
          resolve(JSON.parse(xhr.responseText))
        } catch (error) {
          reject(new Error('响应解析失败'))
        }

      } else {
        reject(new Error(`请求失败（HTTP ${xhr.status}）`))
      }
    }

    xhr.onerror = () => reject(new Error('网络请求出错'))

    xhr.send(data === null ? null : JSON.stringify(data))
  })
}
