<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { onClickOutside, useLocalStorage, useMediaQuery, useTimeoutFn } from "@vueuse/core"
import { providePanelActivity } from "@/lib/panel"
import NavIcon from "@/components/nav-icon.vue"

const props = defineProps<{
  panel: "main" | "admin" | "chats" | "info"
  label: string
  keepOpen?: boolean
}>()

const desktop = useMediaQuery(props.panel === "info" ? "(min-width: 80rem)" : "(min-width: 64rem)")
const pinned = useLocalStorage(`panel.${props.panel}.pinned`, false)
const active = providePanelActivity()
const hovered = ref(false)
const focused = ref(false)
const root = ref<HTMLElement>()
const touched = ref(false)
onClickOutside(root, () => {
  touched.value = false
})
const expanded = computed(
  () =>
    !desktop.value ||
    pinned.value ||
    props.keepOpen ||
    hovered.value ||
    focused.value ||
    touched.value ||
    active.size > 0,
)
const pinLabel = computed(
  () => `${pinned.value ? "Открепить" : "Закрепить"} панель «${props.label}»`,
)

const { start: leave, stop: cancelLeave } = useTimeoutFn(
  () => {
    hovered.value = false
  },
  180,
  { immediate: false },
)

function enter(event: PointerEvent) {
  if (!desktop.value || event.pointerType === "touch") return
  cancelLeave()
  hovered.value = true
}

function reveal() {
  if (!expanded.value) touched.value = true
}

function togglePin() {
  touched.value = false
  pinned.value = !pinned.value
}

function focus(event: FocusEvent) {
  focused.value =
    event.target instanceof Element &&
    event.target.matches(":focus-visible, input, textarea, select, [contenteditable]")
}

watch(desktop, () => {
  hovered.value = false
  focused.value = false
  touched.value = false
})
</script>

<template>
  <div
    ref="root"
    :data-panel="panel"
    :data-expanded="expanded"
    class="min-h-0 min-w-0 shrink-0 flex-col overflow-y-auto overflow-x-hidden motion-safe:transition-[width] motion-safe:duration-200 motion-safe:ease-out"
    :class="[desktop ? 'glass flex' : 'contents', panel === 'info' ? 'hairline-l' : 'hairline-r']"
    @pointerenter="enter"
    @pointerleave="leave()"
    @focusin="focus"
    @focusout="focused = false"
  >
    <div
      v-if="desktop"
      class="flex shrink-0 items-center gap-2 px-3 py-2"
      :class="{ 'flex-row-reverse': panel === 'info' }"
    >
      <button
        type="button"
        class="press grid size-10 shrink-0 cursor-pointer place-items-center rounded-input"
        :class="pinned ? 'chip-accent' : 'pill-idle'"
        :title="pinLabel"
        :aria-label="pinLabel"
        :aria-pressed="pinned"
        @click="togglePin"
      >
        <NavIcon name="clip" :size="18" />
      </button>
      <span
        v-if="expanded"
        class="truncate text-sm font-semibold text-second"
        :class="{ 'gradient-text text-base': panel === 'main' }"
        >{{ label }}</span
      >
    </div>
    <slot :expanded="expanded" :reveal="reveal" />
  </div>
</template>

<style scoped>
[data-panel][data-expanded="false"] {
  width: 64px;
}
[data-panel="main"][data-expanded="true"] {
  width: min(17rem, 19vw);
}
[data-panel="admin"][data-expanded="true"] {
  width: min(18rem, 22vw);
}
:is([data-panel="chats"], [data-panel="info"])[data-expanded="true"] {
  width: min(21rem, 23vw);
}
</style>
