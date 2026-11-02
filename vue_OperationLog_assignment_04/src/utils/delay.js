export function delay(milliseconds = 260) {
  return new Promise((resolve) => {
    window.setTimeout(resolve, milliseconds)
  })
}
