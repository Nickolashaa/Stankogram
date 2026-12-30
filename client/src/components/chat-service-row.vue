<script setup lang="ts">
import { computed, ref } from "vue"
import type { ServiceFieldsFragment } from "@/graphql/fragments/messages.generated"
import { serviceText } from "@/lib/chat-history"
import { formatTime, plural } from "@/lib/format"
import NavIcon from "./nav-icon.vue"

const props = defineProps<{ events: ServiceFieldsFragment[] }>()
const emit = defineEmits<{ jump: [id: number] }>()
const expanded = ref(false)
const grouped = computed(() => props.events.length > 1)
const label = computed(() => {
  const latest = props.events[0]
  return latest?.queueId != null ? `Очередь «${latest.title}»` : "Перекличка"
})
</script>

<template>
  <div
    class="glass hairline flex max-w-full flex-col items-center rounded-2xl px-3 py-1 text-center text-xs leading-5 text-second"
  >
    <button
      v-if="grouped"
      type="button"
      class="flex max-w-full cursor-pointer items-center gap-1 font-medium hover:text-main"
      :aria-expanded="expanded"
      @click="expanded = !expanded"
    >
      <span class="truncate">{{ label }}</span>
      <span class="shrink-0"
        >· {{ events.length }}
        {{ plural(events.length, ["действие", "действия", "действий"]) }}</span
      >
      <NavIcon :name="expanded ? 'chevron-up' : 'chevron-down'" :size="14" />
    </button>
    <div
      v-if="!grouped || expanded"
      class="flex max-w-full flex-col-reverse gap-1"
      :class="{ 'mt-1 border-t border-main/10 pt-1': grouped }"
    >
      <div v-for="event in events" :key="event.id" class="break-words">
        <button
          v-if="event.messageId !== null"
          type="button"
          class="cursor-pointer underline decoration-current/40 underline-offset-2 hover:text-accent"
          @click="emit('jump', event.messageId)"
        >
          {{ serviceText(event) }}
        </button>
        <span v-else>{{ serviceText(event) }}</span>
        <time
          :datetime="event.createdAt"
          class="ml-1.5 inline-block text-[11px] tabular-nums opacity-80"
          >{{ formatTime(event.createdAt) }}</time
        >
      </div>
    </div>
  </div>
</template>
