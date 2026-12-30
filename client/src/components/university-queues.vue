<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { storeToRefs } from "pinia"
import { useAuthStore } from "@/stores/auth"
import { useQueueStore } from "@/stores/queues"
import type { QueueFieldsFragment } from "@/graphql/queries/queues/queues.generated"
import { fullName, initials } from "@/lib/format"
import { notify } from "@/lib/notify"
import Avatar from "@/components/avatar.vue"
import Button from "@/components/button.vue"
import NavIcon from "@/components/nav-icon.vue"

const props = defineProps<{
  universityGroupId: number
  canManage: boolean
  canJoin: boolean
}>()

const authStore = useAuthStore()
const queueStore = useQueueStore()
const { user: currentUser } = storeToRefs(authStore)
const { queuesByGroup } = storeToRefs(queueStore)

const queues = computed(() => queuesByGroup.value[props.universityGroupId] ?? [])

const expandedIds = ref<Set<number>>(new Set())
const busyIds = ref<Set<number>>(new Set())

watch(
  () => props.universityGroupId,
  (universityGroupId) => {
    expandedIds.value = new Set()
    queueStore.fetchQueues(universityGroupId).catch(() => {
      notify.error("Не удалось загрузить очереди")
    })
  },
  { immediate: true },
)

function toggleExpanded(queueId: number) {
  const next = new Set(expandedIds.value)
  if (next.has(queueId)) {
    next.delete(queueId)
  } else {
    next.add(queueId)
  }
  expandedIds.value = next
}

function currentPosition(queue: QueueFieldsFragment): number | null {
  const member = queue.members.find((item) => item.user.id === currentUser.value?.id)
  return member === undefined ? null : member.position
}

async function withBusy(queueId: number, action: () => Promise<void>, errorText: string) {
  busyIds.value = new Set(busyIds.value).add(queueId)
  try {
    await action()
  } catch {
    notify.error(errorText)
  } finally {
    const next = new Set(busyIds.value)
    next.delete(queueId)
    busyIds.value = next
  }
}

async function createQueue() {
  const title = window.prompt("Название очереди")?.trim()
  if (title === undefined || title === "") {
    return
  }

  try {
    await queueStore.createQueue(props.universityGroupId, title)
  } catch {
    notify.error("Не удалось создать очередь")
  }
}

async function renameQueue(queue: QueueFieldsFragment) {
  const title = window.prompt("Новое название очереди", queue.title)?.trim()
  if (title === undefined || title === "" || title === queue.title) {
    return
  }

  await withBusy(
    queue.id,
    () => queueStore.updateQueue(queue.id, title),
    "Не удалось переименовать очередь",
  )
}

async function deleteQueue(queue: QueueFieldsFragment) {
  if (!window.confirm(`Удалить очередь «${queue.title}»?`)) {
    return
  }

  await withBusy(queue.id, () => queueStore.deleteQueue(queue.id), "Не удалось удалить очередь")
}

async function toggleMembership(queue: QueueFieldsFragment) {
  if (currentPosition(queue) === null) {
    await withBusy(queue.id, () => queueStore.joinQueue(queue.id), "Не удалось встать в очередь")
    return
  }

  await withBusy(queue.id, () => queueStore.leaveQueue(queue.id), "Не удалось выйти из очереди")
}

async function moveMember(queue: QueueFieldsFragment, userId: number, position: number) {
  await withBusy(
    queue.id,
    () => queueStore.moveMember(queue.id, userId, position),
    "Не удалось переместить участника",
  )
}
</script>

<template>
  <div class="hairline-b flex flex-col gap-3 px-4 py-5 @sm/meta:px-6">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <span class="text-xs font-semibold tracking-wider text-second uppercase">
        Очереди ({{ queues.length }})
      </span>
      <button
        v-if="canManage"
        type="button"
        class="press flex cursor-pointer items-center gap-1 rounded-full bg-accent/12 px-2.5 py-1 text-xs font-medium text-accent hover:bg-accent/20"
        @click="createQueue"
      >
        <NavIcon name="plus" :size="14" />
        Создать
      </button>
    </div>

    <span v-if="queues.length === 0" class="text-sm text-second">Очередей пока нет</span>

    <div
      v-for="queue in queues"
      :key="queue.id"
      class="glass-field hairline flex flex-col gap-2 rounded-card px-3 py-2.5"
    >
      <div class="flex flex-wrap justify-end items-center gap-1">
        <button
          type="button"
          class="press flex min-w-0 grow basis-36 cursor-pointer items-center gap-2 text-left"
          :title="queue.title"
          @click="toggleExpanded(queue.id)"
        >
          <NavIcon name="queue" :size="16" class="text-second" />
          <span class="truncate text-[15px] font-medium text-main">{{ queue.title }}</span>
          <span class="shrink-0 text-xs text-second">{{ queue.members.length }}</span>
          <NavIcon
            :name="expandedIds.has(queue.id) ? 'chevron-up' : 'chevron-down'"
            :size="16"
            class="text-second"
          />
        </button>
        <div v-if="canManage" class="flex shrink-0">
          <Button
            variant="ghost"
            icon="edit"
            title="Переименовать"
            aria-label="Переименовать"
            :disabled="busyIds.has(queue.id)"
            @click="renameQueue(queue)"
          />
          <Button
            variant="ghost"
            icon="delete"
            title="Удалить очередь"
            aria-label="Удалить очередь"
            :disabled="busyIds.has(queue.id)"
            @click="deleteQueue(queue)"
          />
        </div>
      </div>

      <button
        v-if="canJoin"
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-sm font-medium disabled:cursor-not-allowed disabled:opacity-60"
        :class="
          currentPosition(queue) === null
            ? 'bg-accent/12 text-accent hover:bg-accent/20'
            : 'bg-red-500/10 text-red-600 hover:bg-red-500/18 dark:text-red-400'
        "
        :disabled="busyIds.has(queue.id)"
        @click="toggleMembership(queue)"
      >
        {{
          currentPosition(queue) === null
            ? "Встать в очередь"
            : `Выйти из очереди (вы ${currentPosition(queue)! + 1}-й)`
        }}
      </button>

      <div v-if="expandedIds.has(queue.id)" class="flex flex-col gap-1">
        <span v-if="queue.members.length === 0" class="px-1 py-1 text-sm text-second">
          В очереди никого нет
        </span>
        <div
          v-for="member in queue.members"
          :key="member.id"
          class="flex flex-wrap justify-end items-center gap-1 rounded-input px-1 py-1"
          :class="member.user.id === currentUser?.id ? 'bg-accent/8' : ''"
        >
          <span class="w-6 shrink-0 text-right text-sm font-semibold text-second">
            {{ member.position + 1 }}
          </span>
          <Avatar
            :label="initials(member.user)"
            :src="member.user.avatarUrl"
            :name="fullName(member.user)"
            size="sm"
          />
          <span
            class="min-w-0 grow basis-20 truncate text-sm text-main"
            :title="fullName(member.user)"
          >
            {{ fullName(member.user) }}
          </span>
          <div v-if="canManage" class="flex shrink-0">
            <Button
              variant="ghost"
              icon="chevron-up"
              title="Выше"
              aria-label="Выше"
              :disabled="busyIds.has(queue.id) || member.position === 0"
              @click="moveMember(queue, member.user.id, member.position - 1)"
            />
            <Button
              variant="ghost"
              icon="chevron-down"
              title="Ниже"
              aria-label="Ниже"
              :disabled="busyIds.has(queue.id) || member.position === queue.members.length - 1"
              @click="moveMember(queue, member.user.id, member.position + 1)"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
