<script setup lang="ts">
import { onMounted, onUnmounted } from "vue"

const props = defineProps<{
  open: boolean
}>()

const emit = defineEmits<{
  close: []
}>()

function handleEscape(event: KeyboardEvent) {
  if (props.open && event.key === "Escape") {
    emit("close")
  }
}

onMounted(() => window.addEventListener("keydown", handleEscape))
onUnmounted(() => window.removeEventListener("keydown", handleEscape))
</script>

<template>
  <Teleport to="body">
    <div
      v-if="open"
      class="fixed inset-0 z-50 flex animate-appear items-start justify-center bg-black/45 p-4 backdrop-blur-sm sm:items-center"
      @click.self="emit('close')"
    >
      <slot />
    </div>
  </Teleport>
</template>
