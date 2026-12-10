<script setup lang="ts">
import { computed } from "vue"
import { EChatType } from "@/graphql/base-types"
import { formatNumber, plural } from "@/lib/format"

const props = defineProps<{
  chats: {
    chatId: number
    type: EChatType
    title: string
    universityGroupTitle?: string | null
    messages: number
  }[]
}>()

const max = computed(() => Math.max(1, ...props.chats.map((chat) => chat.messages)))

const rows = computed(() =>
  props.chats.map((chat) => ({
    ...chat,
    name:
      chat.type === EChatType.University ? (chat.universityGroupTitle ?? chat.title) : chat.title,
    kind: chat.type === EChatType.University ? "Учебная группа" : "Групповой чат",
    width: (chat.messages / max.value) * 100,
  })),
)
</script>

<template>
  <ol v-if="rows.length > 0" class="m-0 flex list-none flex-col gap-4 p-0">
    <li
      v-for="row in rows"
      :key="row.chatId"
      class="flex flex-col gap-1.5"
      :aria-label="`${row.name}: ${row.messages} ${plural(row.messages, ['сообщение', 'сообщения', 'сообщений'])}`"
    >
      <div class="flex items-baseline justify-between gap-3">
        <span class="min-w-0 truncate text-[15px] text-main">
          {{ row.name }}
          <span class="text-xs text-second">· {{ row.kind }}</span>
        </span>
        <span class="shrink-0 text-sm font-medium text-main tabular-nums">
          {{ formatNumber(row.messages) }}
        </span>
      </div>
      <div class="h-2 w-full overflow-hidden rounded-full bg-main/6">
        <div class="h-full rounded-full bg-accent" :style="{ width: `max(${row.width}%, 4px)` }" />
      </div>
    </li>
  </ol>
  <p v-else class="m-0 py-6 text-center text-sm text-second">
    За последние 7 дней в групповых чатах не было сообщений
  </p>
</template>
