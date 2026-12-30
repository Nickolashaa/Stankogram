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
  <div class="glass hairline shadow-card @container rounded-card">
    <table
      class="w-full @max-4xl:block @max-4xl:[&>tbody]:block border-collapse text-left text-[15px]"
    >
      <thead class="@max-4xl:hidden whitespace-nowrap">
        <tr class="hairline-b text-xs font-semibold tracking-wider text-second uppercase">
          <th class="px-4 py-3 font-medium">ID</th>
          <th v-if="isUniversity" class="px-4 py-3 font-medium">Группа</th>
          <th class="px-4 py-3 font-medium">{{ isUniversity ? "Чат" : "Название" }}</th>
          <th class="px-4 py-3 font-medium">{{ isUniversity ? "Студентов" : "Участников" }}</th>
          <th class="px-4 py-3 font-medium">{{ isUniversity ? "Старосты" : "Админы" }}</th>
          <th class="px-4 py-3 font-medium">Создан</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="chat in props.chats"
          :key="chat.id"
          class="hairline-b cursor-pointer transition-colors duration-150 last:border-0 hover:bg-main/5 @max-4xl:grid @max-4xl:gap-1.5 @max-4xl:px-4 @max-4xl:py-3 @max-4xl:text-sm @4xl:[&>td]:px-4 @4xl:[&>td]:py-3"
          @click="emit('open', chat)"
          @contextmenu="openContextMenu($event, chat)"
        >
          <td class="text-second"><span class="@4xl:hidden">#</span>{{ chat.id }}</td>
          <td v-if="isUniversity" class="font-medium text-main wrap-anywhere @4xl:min-w-32">
            {{ chat.universityGroup?.title }}
          </td>
          <td class="text-main wrap-anywhere @max-4xl:order-first @max-4xl:font-semibold">
            {{ chat.title }}
          </td>
          <td class="text-main">
            <span class="@4xl:hidden text-second"
              >{{ isUniversity ? "Студентов" : "Участников" }}: </span
            >{{ chat.participants.length }}
          </td>
          <td class="text-main wrap-anywhere">
            <span class="@4xl:hidden text-second">{{ isUniversity ? "Старосты" : "Админы" }}: </span
            >{{ adminNames(chat) }}
          </td>
          <td class="text-second @4xl:whitespace-nowrap">{{ formatDateTime(chat.createdAt) }}</td>
        </tr>
      </tbody>
    </table>
    <p
      v-if="props.chats.length === 0"
      class="sticky left-0 px-5 py-8 text-center text-sm text-second"
    >
      {{ isUniversity ? "Учебные чаты не найдены" : "Групповые чаты не найдены" }}
    </p>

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
