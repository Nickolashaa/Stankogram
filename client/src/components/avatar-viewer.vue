<script setup lang="ts">
import { onKeyStroke } from "@vueuse/core"
import NavIcon from "@/components/nav-icon.vue"

defineProps<{
  src: string
  title: string
}>()

const emit = defineEmits<{ close: [] }>()

onKeyStroke("Escape", () => emit("close"))
</script>

<template>
  <Teleport to="body">
    <div
      class="fixed inset-0 z-60 flex animate-appear flex-col bg-black/85 backdrop-blur-sm"
      @click.self="emit('close')"
    >
      <div class="flex shrink-0 items-center gap-3 px-4 py-3 text-white">
        <span class="min-w-0 flex-1 truncate text-sm font-medium">{{ title }}</span>
        <button
          type="button"
          class="flex h-9 w-9 shrink-0 cursor-pointer items-center justify-center rounded-full text-white/80 hover:bg-white/15 hover:text-white"
          title="Закрыть"
          aria-label="Закрыть"
          @click="emit('close')"
        >
          <NavIcon name="cancel" :size="18" />
        </button>
      </div>
      <div class="flex min-h-0 flex-1 items-center justify-center p-3" @click.self="emit('close')">
        <img
          :src="src"
          :alt="title"
          class="max-h-full max-w-full animate-pop rounded-card object-contain"
        />
      </div>
    </div>
  </Teleport>
</template>
