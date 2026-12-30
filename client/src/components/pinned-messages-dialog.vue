<script setup lang="ts">
import type { PinnedMessage } from "@/stores/messages"
import { formatDateTime, shortName } from "@/lib/format"
import { pinnedPreview } from "@/lib/chat-history"
import Modal from "./modal.vue"
import NavIcon from "./nav-icon.vue"

defineProps<{ pins: PinnedMessage[] }>()
const emit = defineEmits<{ close: []; jump: [id: number] }>()
</script>

<template>
  <Modal open @close="emit('close')">
    <section
      role="dialog"
      aria-modal="true"
      aria-labelledby="pins-title"
      class="glass-strong hairline shadow-float flex max-h-[85dvh] w-full min-w-0 max-w-lg flex-col rounded-card p-3 text-main"
    >
      <header class="hairline-b flex items-center gap-2 pb-2 pl-2">
        <NavIcon name="pin" :size="18" class="text-accent" />
        <h2 id="pins-title" class="flex-1 text-sm font-semibold">Закреплённые сообщения</h2>
        <button
          type="button"
          class="press cursor-pointer rounded-full p-2 text-second hover:bg-main/6 hover:text-main"
          aria-label="Закрыть"
          @click="emit('close')"
        >
          <NavIcon name="cancel" :size="18" />
        </button>
      </header>
      <div class="overflow-y-auto pt-1">
        <button
          v-for="pin in pins"
          :key="pin.id"
          type="button"
          class="flex w-full cursor-pointer flex-col gap-1 rounded-input p-2.5 text-left text-sm hover:bg-main/6"
          @click="emit('jump', pin.id)"
        >
          <span class="flex w-full items-center gap-2">
            <span class="flex-1 truncate font-medium text-accent">{{ shortName(pin.user) }}</span>
            <time class="shrink-0 text-xs text-second" :datetime="pin.createdAt">{{
              formatDateTime(pin.createdAt)
            }}</time>
          </span>
          <span class="line-clamp-2 w-full break-words">{{ pinnedPreview(pin) }}</span>
        </button>
      </div>
    </section>
  </Modal>
</template>
