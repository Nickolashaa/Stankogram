<script setup lang="ts">
import { computed, ref } from "vue"
import type { ChatSummary } from "@/stores/chats"
import { EChatType } from "@/graphql/base-types"
import { formatDateTime, shortName } from "@/lib/format"
import ContextMenu from "@/components/context-menu.vue"

const props = defineProps<{
  chats: ChatSummary[]
  type: EChatType
}>()

const emit = defineEmits<{
  open: [chat: ChatSummary]
  addParticipants: [chat: ChatSummary]
  renameGroup: [chat: ChatSummary]
  delete: [chat: ChatSummary]
}>()

const isUniversity = computed(() => props.type === EChatType.University)

type ChatContextMenu = {
  x: number
  y: number
  chat: ChatSummary
}

const contextMenu = ref<ChatContextMenu | null>(null)

function closeContextMenu() {
  contextMenu.value = null
}

function openContextMenu(event: MouseEvent, chat: ChatSummary) {
  event.preventDefault()
  contextMenu.value = {
    x: event.clientX,
    y: event.clientY,
    chat,
  }
}

function runAction(action: "open" | "addParticipants" | "renameGroup" | "delete") {
  const chat = contextMenu.value?.chat
  closeContextMenu()
  if (chat === undefined) {
    return
  }
  if (action === "open") {
    emit("open", chat)
  } else if (action === "addParticipants") {
    emit("addParticipants", chat)
  } else if (action === "delete") {
    emit("delete", chat)
  } else {
    emit("renameGroup", chat)
  }
}

function adminNames(chat: ChatSummary) {
  const names = chat.participants
    .filter((participant) => participant.isAdmin)
    .map((participant) => shortName(participant.user))
  return names.length > 0 ? names.join(", ") : "—"
}
</script>

<template>
  <div class="glass hairline shadow-card overflow-x-auto rounded-card">
    <table class="w-full border-collapse text-left text-[15px]">
      <thead>
        <tr class="hairline-b text-xs font-semibold tracking-wider text-second uppercase">
          <th class="px-5 py-3 font-medium">ID</th>
          <th v-if="isUniversity" class="px-5 py-3 font-medium">Группа</th>
          <th class="px-5 py-3 font-medium">{{ isUniversity ? "Чат" : "Название" }}</th>
          <th class="px-5 py-3 font-medium">{{ isUniversity ? "Студентов" : "Участников" }}</th>
          <th class="px-5 py-3 font-medium">{{ isUniversity ? "Старосты" : "Админы" }}</th>
          <th class="px-5 py-3 font-medium">Создан</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="chat in props.chats"
          :key="chat.id"
          class="hairline-b cursor-pointer transition-colors duration-150 last:border-0 hover:bg-main/5"
          @click="emit('open', chat)"
          @contextmenu="openContextMenu($event, chat)"
        >
          <td class="px-5 py-3 text-second">{{ chat.id }}</td>
          <td v-if="isUniversity" class="px-5 py-3 font-medium text-main">
            {{ chat.universityGroup?.title }}
          </td>
          <td class="px-5 py-3 text-main">{{ chat.title }}</td>
          <td class="px-5 py-3 text-main">{{ chat.participants.length }}</td>
          <td class="px-5 py-3 text-main">{{ adminNames(chat) }}</td>
          <td class="px-5 py-3 text-second">{{ formatDateTime(chat.createdAt) }}</td>
        </tr>
        <tr v-if="props.chats.length === 0">
          <td :colspan="isUniversity ? 6 : 5" class="px-5 py-8 text-center text-sm text-second">
            {{ isUniversity ? "Учебные группы не найдены" : "Групповые чаты не найдены" }}
          </td>
        </tr>
      </tbody>
    </table>

    <ContextMenu
      v-if="contextMenu"
      :x="contextMenu.x"
      :y="contextMenu.y"
      class="w-60"
      @close="closeContextMenu"
    >
      <span class="truncate px-3 pt-1.5 pb-2 text-xs font-semibold text-second">
        {{ contextMenu.chat.universityGroup?.title ?? contextMenu.chat.title }}
      </span>

      <button
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-left text-sm text-main hover:bg-main/6"
        @click="runAction('open')"
      >
        Открыть карточку
      </button>

      <button
        v-if="!isUniversity"
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-left text-sm text-main hover:bg-main/6"
        @click="runAction('addParticipants')"
      >
        Добавить участников
      </button>

      <button
        v-if="isUniversity"
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-left text-sm text-main hover:bg-main/6"
        @click="runAction('renameGroup')"
      >
        Изменить название группы
      </button>
      <button
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-left text-sm text-red-600 hover:bg-red-500/12 dark:text-red-400"
        @click="runAction('delete')"
      >
        {{ isUniversity ? "Удалить группу" : "Удалить чат" }}
      </button>
    </ContextMenu>
  </div>
</template>
