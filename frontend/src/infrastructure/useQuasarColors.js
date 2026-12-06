import { computed, onMounted, reactive, watch } from 'vue'

// стандартные --q-* + твои кастомные
const VARS = {
  primary: '--q-primary',
  secondary: '--q-secondary',
  accent: '--q-accent',
  positive: '--q-positive',
  negative: '--q-negative',
  info: '--q-info',
  warning: '--q-warning',
  page: '--app-page',
  pageDark: '--app-page-dark',
}

export function useQuasarColors() {
  const colors = reactive({})

  const read = () => {
    const root = getComputedStyle(document.documentElement)
    for (const [key, cssVar] of Object.entries(VARS)) {
      const v = root.getPropertyValue(cssVar).trim()
      if (!v) console.warn(`[useQuasarColors] ${cssVar} is empty`)
      colors[key] = v
    }
  }

  onMounted(read)

  watch(() => document.documentElement.className, read)

  const palette = computed(() => [colors.positive, colors.warning, colors.negative])

  return { colors, palette }
}
