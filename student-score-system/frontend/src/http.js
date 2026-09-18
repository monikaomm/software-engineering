// ============================================================
// 接口请求的页面作用域
// ------------------------------------------------------------
// 每个页面都在自己的 onMounted 里直接 fetch，页面切走之后这些请求
// 并不会停下来。浏览器对同一个 host 只允许 6 个并发连接，多出来的
// 只能排队，而队列前面的正是上一个、上上个页面留下的废请求。
//
// 快速来回切页面时，会积压几十个已经没人要的请求，当前页面的数据
// 只能排在它们后面，表现就是「页面卡住不动，刷新一下又好了」——
// 因为刷新会把所有请求一次性中止掉。
//
// 这里统一接管对后端的 GET 请求：
//   · 路由开始切换时把上一个页面的请求全部 abort，连接立刻释放；
//   · 被 abort 的请求不 reject，而是返回一个永远不落定的 Promise。
//     否则各页面 catch 里的 alert('获取失败') 会在每次切页时乱弹。
//   · 只接管 GET。新增/修改/删除这类写操作不能被切页打断，
//     否则数据库已经改了、界面却不知道。
// ============================================================

const API_HOST = '127.0.0.1:8000'

const nativeFetch = window.fetch.bind(window)

// 当前还在飞的 GET 请求
const pending = new Set()


// ============================================================
// 中止上一个页面的请求（由路由在切换前调用）
// ============================================================

export function cancelPendingRequests() {

  pending.forEach(item => {

    item.controller.abort()

  })

  pending.clear()

}


window.fetch = function (input, init) {

  const url =
    typeof input === 'string'
      ? input
      : (input && input.url) || ''


  const method = (
    (init && init.method) ||
    (typeof input === 'object' && input && input.method) ||
    'GET'
  ).toUpperCase()


  // 只接管后端的读请求：
  // Vite 的 HMR、静态资源、以及所有写接口一律放行
  if (
    !url.includes(API_HOST) ||
    method !== 'GET'
  ) {

    return nativeFetch(input, init)

  }


  const item = {
    controller: new AbortController()
  }

  pending.add(item)


  return nativeFetch(
    input,
    {
      ...init,
      signal: item.controller.signal
    }
  ).then(

    response => {

      pending.delete(item)

      return response

    },

    error => {

      pending.delete(item)


      // 页面已经切走，这个结果没人要了：
      // 返回一个永远不落定的 Promise，让调用方安静地停在这里，
      // 既不更新已经卸载的组件，也不弹「获取失败」。
      if (item.controller.signal.aborted) {

        return new Promise(() => {})

      }


      throw error

    }

  )

}
