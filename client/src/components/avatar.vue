<script setup lang="ts">
import { usePanelActivity } from "@/lib/panel"
import { computed, ref, watch } from "vue"
import AvatarViewer from "@/components/avatar-viewer.vue"

const props = withDefaults(
  defineProps<{
    label: string
    src?: string | null
    name?: string
    size?: "sm" | "md" | "lg"
    online?: boolean
    zoom?: boolean
  }>(),
  {
    src: null,
    name: "",
    size: "md",
    online: false,
    zoom: true,
  },
)

const emit = defineEmits<{
  failed: []
}>()

const failed = ref(false)
const loaded = ref(false)
const viewerOpen = ref(false)
usePanelActivity(() => viewerOpen.value)

const zoomable = computed(() => props.zoom && loaded.value && props.src !== null)

function handleError() {
  failed.value = true
  loaded.value = false
  emit("failed")
}

function handleClick(event: MouseEvent) {
  if (!zoomable.value) {
    return
  }
  event.stopPropagation()
  event.preventDefault()
  viewerOpen.value = true
}

watch(
  () => props.src,
  () => {
    failed.value = false
    loaded.value = false
  },
)
</script>

<template>
  <span
    class="avatar-surface relative flex shrink-0 items-center justify-center rounded-full font-semibold text-accent"
    :class="{
      'h-9 w-9 text-xs': size === 'sm',
      'h-11 w-11 text-sm': size === 'md',
      'h-14 w-14 text-base': size === 'lg',
      'cursor-zoom-in': zoomable,
    }"
    @click="handleClick"
  >
    <img
      v-if="src && !failed"
      :src="src"
      alt=""
      class="h-full w-full rounded-full object-cover"
      @load="loaded = true"
      @error="handleError"
    />
    <template v-else>{{ label }}</template>
    <span
      v-if="online"
      class="absolute right-0 bottom-0 rounded-full bg-green-500 ring-2 ring-card"
      :class="{
        'h-2.5 w-2.5': size === 'sm',
        'h-3 w-3': size === 'md',
        'h-3.5 w-3.5': size === 'lg',
      }"
    />
    <AvatarViewer v-if="viewerOpen && src" :src="src" :title="name" @close="viewerOpen = false" />
  </span>
</template>
