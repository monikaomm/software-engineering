<template>
  <canvas ref="canvas" class="ink-field" aria-hidden="true"></canvas>
</template>


<script setup>
// ============================================================
// 登录页左侧的水墨数据波纹
// ------------------------------------------------------------
// 画的是「一张横线本 + 几条正在流动的成绩曲线」：
//   · 底下一层极淡的横线，像成绩册的纸面；
//   · 上面几十条细曲线，用两三个正弦叠加，慢慢漂移；
//   · 中间一条墨色重线、一条墨绿重线，其它都很淡 —— 层级靠
//     浓淡，不靠颜色。
//
// 动效的分寸参考了错题本项目的做法：一律 cubic-bezier 缓出、
// 时长在 0.2~0.9s 之间，进场只做一次（从平直「画」成波浪），
// 之后只保留极慢的漂移；系统设了「减少动态效果」就只画静态一帧。
// ============================================================

import { onBeforeUnmount, onMounted, ref } from 'vue'

const canvas = ref(null)

const INK = '27, 31, 28'      // --ink
const PASS = '47, 107, 79'   // --pass

let ctx = null
let raf = 0
let width = 0
let height = 0
let startAt = 0
let visible = true
let resizeObserver = null
let grain = null
let grainPattern = null
let pointerHandler = null
let pointerBound = false

// 鼠标轻微位移带来的视差（只在精细指针设备上生效）
const parallax = { x: 0, y: 0 }

const reduceMotion = typeof window !== 'undefined'
  && window.matchMedia
  && window.matchMedia('(prefers-reduced-motion: reduce)').matches


// 缓出：起步快、落点稳（和错题本 tokens.css 里的 --ease 一致）
function easeOut(t) {
  return 1 - Math.pow(1 - t, 3)
}


function resize() {

  const el = canvas.value
  if (!el) return

  const dpr = Math.min(window.devicePixelRatio || 1, 2)

  const rect = el.getBoundingClientRect()

  width = Math.max(1, Math.round(rect.width))
  height = Math.max(1, Math.round(rect.height))

  el.width = Math.round(width * dpr)
  el.height = Math.round(height * dpr)

  ctx = el.getContext('2d')
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)

  // 纸纹：只在尺寸变化时重建一次
  if (!grain) grain = makeGrain()

  grainPattern = ctx.createPattern(grain, 'repeat')

}


/** 一张 140×140 的噪点，铺满整块当纸纹。生成一次，之后只做 pattern 填充。 */
function makeGrain() {

  const tile = document.createElement('canvas')
  tile.width = 140
  tile.height = 140

  const tileCtx = tile.getContext('2d')
  const image = tileCtx.createImageData(tile.width, tile.height)
  const data = image.data

  for (let i = 0; i < data.length; i += 4) {

    data[i] = 27
    data[i + 1] = 31
    data[i + 2] = 28
    data[i + 3] = Math.random() * 14

  }

  tileCtx.putImageData(image, 0, 0)

  return tile

}


function drawRuling() {

  ctx.strokeStyle = `rgba(${INK}, .05)`
  ctx.lineWidth = 1

  const step = 22

  for (let y = step; y < height; y += step) {

    ctx.beginPath()
    ctx.moveTo(0, Math.round(y) + 0.5)
    ctx.lineTo(width, Math.round(y) + 0.5)
    ctx.stroke()

  }

}


/**
 * 一条曲线：三个不同频率的正弦叠加，越靠中间振幅越大，
 * 所以整体像一片被风掠过的布，而不是一堆平行线。
 */
function curveY(u, p, time, amp) {

  return (
    Math.sin(u * 5.2 + p * 4.0 + time * 0.42) * amp
    + Math.sin(u * 11.0 - time * 0.31 + p * 2.2) * amp * 0.34
    + Math.cos(u * 2.4 + time * 0.17 + p * 1.1) * amp * 0.46
  )

}


function draw(time, intro) {

  ctx.clearRect(0, 0, width, height)

  drawRuling()

  // 底光：右下角一点极淡的墨绿、左上角一点墨色，
  // 让白纸不是死白，线也有前后。
  const washA = ctx.createRadialGradient(
    width * 0.86, height * 0.88, 0,
    width * 0.86, height * 0.88, Math.max(width, height) * 0.7
  )
  washA.addColorStop(0, `rgba(${PASS}, .045)`)
  washA.addColorStop(1, 'rgba(253, 253, 252, 0)')
  ctx.fillStyle = washA
  ctx.fillRect(0, 0, width, height)

  const washB = ctx.createRadialGradient(
    width * 0.1, height * 0.06, 0,
    width * 0.1, height * 0.06, Math.max(width, height) * 0.55
  )
  washB.addColorStop(0, `rgba(${INK}, .028)`)
  washB.addColorStop(1, 'rgba(253, 253, 252, 0)')
  ctx.fillStyle = washB
  ctx.fillRect(0, 0, width, height)

  const count = 28

  // 曲线只占下半张纸：上面留给字，下面是「一片正在走的成绩曲线」。
  // 1.3 次方让上半密、下半疏，像隔着一片地往远处看。
  const BASE_TOP = 0.44
  const BASE_SPAN = 0.52

  const baseYOf = (p) => height * (BASE_TOP + BASE_SPAN * Math.pow(p, 1.3))

  // 两条「重线」：一条墨、一条墨绿，位置固定在中间偏上下
  const darkIndex = Math.round(count * 0.6)
  const passIndex = Math.round(count * 0.36)

  // 波长不跟着屏幕宽度拉伸：固定按 900px 一个尺度算，
  // 宽屏上就是多几个波峰，而不是把波形拉扁。
  const WAVE_SPAN = 900

  for (let i = 0; i < count; i += 1) {

    const p = count === 1 ? 0.5 : i / (count - 1)

    const baseY = baseYOf(p)

    // 中间振幅大、两端收敛；每条再错开一点，避免像梳子
    const bell = Math.sin(p * Math.PI)
    const jitter = 0.7 + 0.5 * Math.abs(Math.sin(i * 1.73))

    const amp = height * (0.006 + 0.055 * bell) * jitter * intro

    ctx.beginPath()

    for (let x = 0; x <= width; x += 7) {

      const u = x / WAVE_SPAN

      const y = baseY + curveY(u, p, time, amp)

      if (x === 0) {
        ctx.moveTo(x, y)
      } else {
        ctx.lineTo(x, y)
      }

    }

    if (i === darkIndex) {

      ctx.strokeStyle = `rgba(${INK}, .38)`
      ctx.lineWidth = 1.1

    } else if (i === passIndex) {

      ctx.strokeStyle = `rgba(${PASS}, .4)`
      ctx.lineWidth = 1

    } else {

      ctx.strokeStyle = `rgba(${INK}, ${(0.018 + 0.1 * bell * bell).toFixed(3)})`
      ctx.lineWidth = 0.85

    }

    ctx.stroke()

  }


  // 墨绿线上的一颗点：整张图唯一的「实心」，慢慢来回走
  const dotP = 0.36
  const dotU = 0.34 + 0.2 * Math.sin(time * 0.11)
  const dotBell = Math.sin(dotP * Math.PI)
  const dotAmp = height * (0.006 + 0.055 * dotBell)
    * (0.7 + 0.5 * Math.abs(Math.sin(Math.round(count * 0.36) * 1.73)))
    * intro

  const dotX = dotU * WAVE_SPAN
  const dotY = baseYOf(dotP) + curveY(dotU, dotP, time, dotAmp)

  ctx.beginPath()
  ctx.arc(dotX, dotY, 6, 0, Math.PI * 2)
  ctx.fillStyle = `rgba(${PASS}, .07)`
  ctx.fill()

  ctx.beginPath()
  ctx.arc(dotX, dotY, 2.4, 0, Math.PI * 2)
  ctx.fillStyle = `rgba(${PASS}, .85)`
  ctx.fill()


  // 边缘柔化：左侧、顶部、底部向纸色淡出，
  // 文字压在线条上也依然干净。
  fadeEdge()

  // 纸纹压在全部内容之上，画面才有「印在纸上」的质感
  if (grainPattern) {

    ctx.fillStyle = grainPattern
    ctx.fillRect(0, 0, width, height)

  }

}


/** 用纸色把图案的边缘擦淡，避免硬邦邦地切在边框上 */
function fadeEdge() {

  const paper = '253, 253, 252'

  const left = ctx.createLinearGradient(0, 0, 96, 0)
  left.addColorStop(0, `rgba(${paper}, .95)`)
  left.addColorStop(1, `rgba(${paper}, 0)`)
  ctx.fillStyle = left
  ctx.fillRect(0, 0, 96, height)

  const top = ctx.createLinearGradient(0, 0, 0, 150)
  top.addColorStop(0, `rgba(${paper}, .92)`)
  top.addColorStop(1, `rgba(${paper}, 0)`)
  ctx.fillStyle = top
  ctx.fillRect(0, 0, width, 150)

  const bottom = ctx.createLinearGradient(0, height - 80, 0, height)
  bottom.addColorStop(0, `rgba(${paper}, 0)`)
  bottom.addColorStop(1, `rgba(${paper}, .9)`)
  ctx.fillStyle = bottom
  ctx.fillRect(0, height - 80, width, 80)

  // 右边贴着版心边框，也留一点余地
  const right = ctx.createLinearGradient(width - 44, 0, width, 0)
  right.addColorStop(0, `rgba(${paper}, 0)`)
  right.addColorStop(1, `rgba(${paper}, .8)`)
  ctx.fillStyle = right
  ctx.fillRect(width - 44, 0, 44, height)

}


function frame(now) {

  if (!startAt) startAt = now

  const elapsed = now - startAt

  // 进场：0 → 1，900ms 缓出，曲线从平直展开成波浪
  const intro = easeOut(Math.min(1, elapsed / 900))

  // 之后只留极慢的漂移
  const time = elapsed / 1000

  draw(time, intro)

  if (reduceMotion) return

  raf = requestAnimationFrame(frame)

}


function onVisibility() {
  visible = !document.hidden

  if (!visible) {

    cancelAnimationFrame(raf)
    raf = 0

  } else if (!reduceMotion && !raf) {

    startAt = 0
    raf = requestAnimationFrame(frame)

  }

}


onMounted(() => {

  resize()

  if (reduceMotion) {
    draw(0, 1)
    return
  }

  raf = requestAnimationFrame(frame)

  bindPointer()

  if (typeof ResizeObserver !== 'undefined') {

    resizeObserver = new ResizeObserver(() => {
      resize()
      draw(performance.now() / 1000, 1)
    })

    resizeObserver.observe(canvas.value)

  } else {

    window.addEventListener('resize', resize)

  }

  document.addEventListener('visibilitychange', onVisibility)

})


/**
 * 鼠标位置映射成几像素的位移。
 * 只给「精细指针」设备（有鼠标的电脑）绑，手机上不做多余的事；
 * 位移很小，且用很长的缓出，是余光里的动，不是跟着鼠标跑。
 */
function bindPointer() {

  if (!window.matchMedia || !window.matchMedia('(pointer: fine)').matches) {
    return
  }

  pointerHandler = (event) => {

    const el = canvas.value
    if (!el) return

    const rect = el.getBoundingClientRect()

    const nx = (event.clientX - (rect.left + rect.width / 2)) / Math.max(1, rect.width)
    const ny = (event.clientY - (rect.top + rect.height / 2)) / Math.max(1, rect.height)

    el.style.transform = `translate3d(${(nx * 12).toFixed(1)}px, ${(ny * 9).toFixed(1)}px, 0) scale(1.015)`

  }

  window.addEventListener('pointermove', pointerHandler, { passive: true })

  pointerBound = true

}


onBeforeUnmount(() => {

  cancelAnimationFrame(raf)

  resizeObserver?.disconnect()

  if (pointerBound && pointerHandler) {
    window.removeEventListener('pointermove', pointerHandler)
  }

  document.removeEventListener('visibilitychange', onVisibility)

  window.removeEventListener('resize', resize)

})

</script>


<style scoped>

.ink-field {
  display: block;
  width: 100%;
  height: 100%;
  pointer-events: none;

  /* 视差用 transform 缓动，不触发重排 */
  transition: transform .9s cubic-bezier(.22, .61, .36, 1);
  will-change: transform;
}

</style>
