<script setup lang="ts">
import { computed, ref, watch } from "vue"
import type { PinnedMessage } from "@/stores/messages"
import { pinnedPreview } from "@/lib/chat-history"
import NavIcon from "./nav-icon.vue"
import PinnedMessagesDialog from "./pinned-messages-dialog.vue"

const props = defineProps<{ pins: PinnedMessage[] }>()
const emit = defineEmits<{ jump: [id: number] }>()
const index = ref(0)
const current = computed(() => props.pins[index.value])
const showList = ref(false)
watch(
  () => props.pins.map((item) => item.id).join(","),
  () => {
    index.value = 0
  },
)

function select(id: number) {
  showList.value = false
  emit("jump", id)
  index.value = (props.pins.findIndex((item) => item.id === id) + 1) % props.pins.length
}
</script>

<template>
  <div v-if="current" class="glass hairline-b flex shrink-0 items-center gap-1 px-3 py-1 lg:px-5">
    <button
      type="button"
      class="flex min-w-0 flex-1 cursor-pointer items-center gap-2.5 rounded-input px-2 py-1 text-left hover:bg-main/5"
      @click="select(current.id)"
    >
      <NavIcon name="pin" :size="17" class="text-accent" />
      <span class="min-w-0 flex-1 border-l-2 border-accent/50 pl-2">
        <span class="flex items-center gap-2 text-xs">
          <span class="truncate font-semibold text-accent">Закреплённое сообщение</span>
          <span v-if="pins.length > 1" class="shrink-0 tabular-nums text-second"
            >{{ index + 1 }} из {{ pins.length }}</span
          >
        </span>
        <span class="block truncate text-sm text-main">{{ pinnedPreview(current) }}</span>
      </span>
    </button>
    <button
      type="button"
      class="press cursor-pointer rounded-full p-2.5 text-second hover:bg-main/6 hover:text-main"
      title="Все закреплённые сообщения"
      aria-label="Все закреплённые сообщения"
      @click="showList = true"
    >
      <NavIcon name="list" :size="18" />
    </button>
    <PinnedMessagesDialog v-if="showList" :pins="pins" @close="showList = false" @jump="select" />
  </div>
</template>
