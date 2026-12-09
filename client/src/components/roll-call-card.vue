<script setup lang="ts">
import { computed, ref } from "vue"
import { useNow } from "@vueuse/core"
import { useMessageStore } from "@/stores/messages"
import type { ChatParticipantItem } from "@/stores/chats"
import type { RollCallFieldsFragment } from "@/graphql/mutations/roll-calls/mark-roll-call.generated"
import { formatDateTime, formatTime, isSameDay, shortName } from "@/lib/format"
import { notify } from "@/lib/notify"
import NavIcon from "@/components/nav-icon.vue"

const props = defineProps<{
  rollCall: RollCallFieldsFragment
  participants: ChatParticipantItem[]
  currentUserId: number | undefined
}>()

const messageStore = useMessageStore()

const now = useNow({ interval: 1000 })
const expanded = ref(false)
const busy = ref(false)

const deadline = computed(() => new Date(props.rollCall.deadline))
const isOpen = computed(() => deadline.value > now.value)

const deadlineLabel = computed(() =>
  isSameDay(props.rollCall.deadline, now.value.toISOString())
    ? formatTime(props.rollCall.deadline)
    : formatDateTime(props.rollCall.deadline),
)

const markedUserIds = computed(() => new Set(props.rollCall.marks.map((mark) => mark.user.id)))

const isMarked = computed(
  () => props.currentUserId !== undefined && markedUserIds.value.has(props.currentUserId),
)

const isParticipant = computed(() =>
  props.participants.some((participant) => participant.user.id === props.currentUserId),
)

const notMarked = computed(() =>
  props.participants
    .map((participant) => participant.user)
    .filter((user) => !markedUserIds.value.has(user.id)),
)

async function toggleMark() {
  busy.value = true
  try {
    if (isMarked.value) {
      await messageStore.unmarkRollCall(props.rollCall.id)
    } else {
      await messageStore.markRollCall(props.rollCall.id)
    }
  } catch {
    notify.error(isMarked.value ? "Не удалось снять отметку" : "Не удалось отметиться")
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="mt-2 flex flex-col gap-2 rounded-input bg-current/8 px-3 py-2.5" @dblclick.stop>
    <div class="flex items-center gap-1.5 text-xs font-medium opacity-80">
      <NavIcon name="save" :size="14" />
      <span>{{ isOpen ? `Перекличка до ${deadlineLabel}` : "Перекличка завершена" }}</span>
    </div>

    <span class="text-sm font-semibold">
      Отметились: {{ rollCall.marks.length }} из {{ participants.length }}
    </span>

    <button
      v-if="isOpen && isParticipant"
      type="button"
      class="press flex cursor-pointer items-center justify-center gap-1.5 rounded-input px-3 py-2 text-sm font-semibold disabled:cursor-not-allowed disabled:opacity-60"
      :class="isMarked ? 'bg-current/10 hover:bg-current/16' : 'bg-current/18 hover:bg-current/26'"
      :disabled="busy"
      @click.stop="toggleMark"
    >
      <NavIcon v-if="isMarked" name="save" :size="16" />
      {{ isMarked ? "Вы отметились · отменить" : "Отметиться" }}
    </button>
    <span v-else-if="isParticipant" class="text-xs opacity-80">
      {{ isMarked ? "Вы отметились" : "Вы не отметились" }}
    </span>

    <button
      type="button"
      class="press flex cursor-pointer items-center gap-1 self-start text-xs font-medium opacity-80 hover:opacity-100"
      @click.stop="expanded = !expanded"
    >
      {{ expanded ? "Скрыть список" : "Показать список" }}
      <NavIcon :name="expanded ? 'chevron-up' : 'chevron-down'" :size="14" />
    </button>

    <div v-if="expanded" class="flex flex-col gap-2 text-sm">
      <div class="flex flex-col gap-0.5">
        <span class="text-xs font-semibold opacity-70">Отметились</span>
        <span v-if="rollCall.marks.length === 0" class="opacity-70">Пока никого</span>
        <span v-for="mark in rollCall.marks" :key="mark.id" class="flex justify-between gap-3">
          <span class="truncate">{{ shortName(mark.user) }}</span>
          <span class="shrink-0 text-xs opacity-70">{{ formatTime(mark.createdAt) }}</span>
        </span>
      </div>
      <div v-if="notMarked.length > 0" class="flex flex-col gap-0.5">
        <span class="text-xs font-semibold opacity-70">Не отметились</span>
        <span v-for="user in notMarked" :key="user.id" class="truncate opacity-80">
          {{ shortName(user) }}
        </span>
      </div>
    </div>
  </div>
</template>
