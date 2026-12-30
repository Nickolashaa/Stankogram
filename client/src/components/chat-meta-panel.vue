<script setup lang="ts">
import { usePanelActivity } from "@/lib/panel"
import { computed, nextTick, ref, watch } from "vue"
import { storeToRefs } from "pinia"
import type { ChatSummary, ChatParticipantItem } from "@/stores/chats"
import { useAuthStore } from "@/stores/auth"
import { useChatStore, privatePeer, universityChatErrorText } from "@/stores/chats"
import { EChatType } from "@/graphql/base-types"
import { fullName, chatInitials, initials } from "@/lib/format"
import { participantBadges } from "@/lib/badges"
import { presenceLabel } from "@/lib/presence"
import { notify } from "@/lib/notify"
import Badge from "@/components/badge.vue"
import Button from "@/components/button.vue"
import NavIcon from "@/components/nav-icon.vue"
import Avatar from "@/components/avatar.vue"
import AvatarPicker from "@/components/avatar-picker.vue"
import AddParticipantsDialog from "@/components/add-participants-dialog.vue"
import ContextMenu from "@/components/context-menu.vue"
import UniversityQueues from "@/components/university-queues.vue"

const props = withDefaults(
  defineProps<{
    chat: ChatSummary
    manage?: boolean
    variant?: "sidebar" | "page" | "dialog"
  }>(),
  {
    manage: false,
    variant: "sidebar",
  },
)

const emit = defineEmits<{ left: []; close: []; delete: [] }>()

const variantClasses = {
  sidebar: "min-h-28 flex-1",
  page: "glass h-full hairline shadow-card min-w-0 flex-1 rounded-card",
  dialog:
    "glass-strong hairline shadow-float max-h-[calc(100dvh-2rem)] max-w-lg animate-pop rounded-card sm:max-h-[85vh]",
}

const chatTypeLabels: Record<EChatType, string> = {
  [EChatType.Private]: "Личный чат",
  [EChatType.Public]: "Групповой чат",
  [EChatType.University]: "Университетский чат",
}

const authStore = useAuthStore()
const chatStore = useChatStore()
const { user: currentUser } = storeToRefs(authStore)

const isGroupChat = computed(() => props.chat.type !== EChatType.Private)

const peer = computed(() =>
  currentUser.value ? privatePeer(props.chat, currentUser.value.id) : null,
)

const peerPresence = computed(() => peer.value?.user ?? null)

const currentParticipant = computed(
  () => props.chat.participants.find((item) => item.user.id === currentUser.value?.id) ?? null,
)

const isCurrentUserAdmin = computed(
  () => isGroupChat.value && (props.manage || currentParticipant.value?.isAdmin === true),
)

const isUniversity = computed(() => props.chat.type === EChatType.University)

const canManageParticipants = computed(
  () => isCurrentUserAdmin.value && (props.manage || !isUniversity.value),
)

const canChangeParticipants = computed(() => isCurrentUserAdmin.value && !isUniversity.value)

const editingGroupName = ref(false)
const groupNameDraft = ref("")
const savingGroupName = ref(false)

function startEditGroupName() {
  groupNameDraft.value = props.chat.universityGroup?.title ?? ""
  editingGroupName.value = true
}

function cancelEditGroupName() {
  editingGroupName.value = false
}

async function saveGroupName() {
  const universityGroup = props.chat.universityGroup
  const value = groupNameDraft.value.trim()
  if (!universityGroup || value === "" || value === universityGroup.title) {
    editingGroupName.value = false
    return
  }

  savingGroupName.value = true
  try {
    await chatStore.updateUniversityGroup(universityGroup.id, value)
    editingGroupName.value = false
  } catch (error) {
    notify.error(universityChatErrorText(error) ?? "Не удалось обновить название группы")
  } finally {
    savingGroupName.value = false
  }
}

const editingTitle = ref(false)
const titleDraft = ref("")
const savingTitle = ref(false)

function startEditTitle() {
  titleDraft.value = props.chat.title
  editingTitle.value = true
}

function cancelEditTitle() {
  editingTitle.value = false
}

async function saveTitle() {
  const value = titleDraft.value.trim()
  if (value === "" || value === props.chat.title) {
    editingTitle.value = false
    return
  }

  savingTitle.value = true
  try {
    await chatStore.updateChatTitle(props.chat.id, value)
    editingTitle.value = false
  } catch {
    notify.error("Не удалось обновить название чата")
  } finally {
    savingTitle.value = false
  }
}

async function toggleAdmin(participant: ChatParticipantItem) {
  try {
    await chatStore.setParticipantPermissions(
      props.chat.id,
      participant.user.id,
      !participant.isAdmin,
      participant.isMuted,
    )
  } catch {
    notify.error("Не удалось изменить права участника")
  }
}

async function toggleMute(participant: ChatParticipantItem) {
  try {
    await chatStore.setParticipantPermissions(
      props.chat.id,
      participant.user.id,
      participant.isAdmin,
      !participant.isMuted,
    )
  } catch {
    notify.error("Не удалось изменить статус участника")
  }
}

async function removeParticipant(participant: ChatParticipantItem) {
  if (!window.confirm(`Удалить ${fullName(participant.user)} из чата?`)) {
    return
  }

  try {
    await chatStore.removeParticipant(props.chat.id, participant.user.id)
    notify.success("Участник удалён из чата")
  } catch {
    notify.error("Не удалось удалить участника")
  }
}

const canLeave = computed(
  () => !props.manage && props.chat.type === EChatType.Public && currentParticipant.value !== null,
)

const leaving = ref(false)

async function leaveChat() {
  if (!window.confirm(`Выйти из чата «${props.chat.title}»?`)) {
    return
  }

  leaving.value = true
  try {
    await chatStore.leaveChat(props.chat.id)
    notify.success("Вы вышли из чата")
    emit("left")
  } catch {
    notify.error("Не удалось выйти из чата")
  } finally {
    leaving.value = false
  }
}

const addParticipantsOpen = ref(false)

type ParticipantContextMenu = {
  x: number
  y: number
  participant: ChatParticipantItem
}

const contextMenu = ref<ParticipantContextMenu | null>(null)

usePanelActivity(
  () =>
    editingTitle.value ||
    editingGroupName.value ||
    addParticipantsOpen.value ||
    !!contextMenu.value,
)

const info = ref<HTMLElement>()
const users = ref<HTMLElement>()
const queue = ref<HTMLElement>()

async function showSection(section: "info" | "users" | "queue") {
  await nextTick()
  const target = { info, users, queue }[section].value
  target?.focus({ preventScroll: true })
  target?.scrollIntoView({ block: "start" })
}

defineExpose({ showSection })

function closeContextMenu() {
  contextMenu.value = null
}

function handleContextMenu(event: MouseEvent, participant: ChatParticipantItem) {
  if (!canManageParticipants.value) {
    return
  }
  event.preventDefault()
  const trigger = event.currentTarget
  const button = trigger instanceof HTMLButtonElement ? trigger.getBoundingClientRect() : null
  contextMenu.value = {
    x: button?.left ?? event.clientX,
    y: button?.bottom ?? event.clientY,
    participant,
  }
}

async function handleMenuToggleAdmin() {
  const participant = contextMenu.value?.participant
  closeContextMenu()
  if (participant !== undefined) {
    await toggleAdmin(participant)
  }
}

async function handleMenuToggleMute() {
  const participant = contextMenu.value?.participant
  closeContextMenu()
  if (participant !== undefined) {
    await toggleMute(participant)
  }
}

async function handleMenuRemove() {
  const participant = contextMenu.value?.participant
  closeContextMenu()
  if (participant !== undefined) {
    await removeParticipant(participant)
  }
}

watch(
  () => props.chat.id,
  () => closeContextMenu(),
)
</script>

<template>
  <div
    class="@container/meta flex min-w-0 w-full flex-col overflow-y-auto wrap-anywhere [&>*]:shrink-0"
    :class="variantClasses[variant]"
  >
    <div
      ref="info"
      tabindex="-1"
      class="hairline-b flex items-center gap-2 px-3 py-5 @sm/meta:px-6 @sm/meta:gap-3"
    >
      <AvatarPicker
        v-if="isCurrentUserAdmin"
        v-show="!editingTitle"
        :label="chatInitials(chat.title)"
        :src="chat.avatarUrl"
        size="lg"
        :upload="(file) => chatStore.updateChatAvatar(chat.id, file)"
        :remove="() => chatStore.deleteChatAvatar(chat.id)"
      />
      <Avatar
        v-else
        :label="chatInitials(chat.title)"
        :src="chat.avatarUrl"
        :name="chat.title"
        size="lg"
        :online="peerPresence?.isOnline ?? false"
      />

      <div class="flex min-w-0 flex-1 flex-col gap-1">
        <div class="flex items-center gap-1">
          <template v-if="editingTitle">
            <input
              v-model="titleDraft"
              autofocus
              class="glass-field hairline h-10 min-w-0 flex-1 rounded-input px-3 text-[15px] font-semibold text-main outline-none transition-[border-color,box-shadow] duration-150 focus-glow"
              @keyup.enter="saveTitle"
              @keyup.esc="cancelEditTitle"
            />
            <Button
              variant="ghost"
              icon="save"
              class="!text-accent hover:!text-accent-hover"
              title="Сохранить"
              aria-label="Сохранить"
              :disabled="savingTitle"
              @click="saveTitle"
            />
            <Button
              variant="ghost"
              icon="cancel"
              title="Отмена"
              aria-label="Отмена"
              @click="cancelEditTitle"
            />
          </template>
          <template v-else>
            <h2
              :title="chat.title"
              class="m-0 min-w-0 flex-1 truncate text-lg font-semibold text-main"
            >
              {{ chat.title }}
            </h2>
            <Button
              v-if="isCurrentUserAdmin"
              variant="ghost"
              icon="edit"
              title="Изменить название"
              aria-label="Изменить название"
              @click="startEditTitle"
            />
          </template>
        </div>
        <span
          class="text-sm"
          :class="peerPresence?.isOnline ? 'text-green-600 dark:text-green-400' : 'text-second'"
        >
          {{ peerPresence !== null ? presenceLabel(peerPresence) : chatTypeLabels[chat.type] }}
        </span>
      </div>

      <button
        v-if="variant !== 'sidebar'"
        type="button"
        class="press flex h-9 w-9 shrink-0 cursor-pointer items-center justify-center self-start rounded-full text-second hover:bg-main/6 hover:text-main"
        aria-label="Закрыть"
        @click="emit('close')"
      >
        <NavIcon name="cancel" />
      </button>
    </div>

    <div v-if="isUniversity" class="hairline-b flex flex-col gap-2 px-4 py-5 @sm/meta:px-6">
      <span class="text-xs font-semibold tracking-wider text-second uppercase">
        Учебная группа
      </span>
      <div class="flex items-center gap-2">
        <template v-if="editingGroupName">
          <input
            v-model="groupNameDraft"
            autofocus
            class="glass-field hairline h-10 min-w-0 flex-1 rounded-input px-3 text-[15px] font-medium text-main outline-none transition-[border-color,box-shadow] duration-150 focus-glow"
            @keyup.enter="saveGroupName"
            @keyup.esc="cancelEditGroupName"
          />
          <Button
            variant="ghost"
            icon="save"
            class="!text-accent hover:!text-accent-hover"
            title="Сохранить"
            aria-label="Сохранить"
            :disabled="savingGroupName"
            @click="saveGroupName"
          />
          <Button
            variant="ghost"
            icon="cancel"
            title="Отмена"
            aria-label="Отмена"
            @click="cancelEditGroupName"
          />
        </template>
        <template v-else>
          <span class="min-w-0 flex-1 truncate text-[15px] font-medium text-main">
            {{ chat.universityGroup?.title }}
          </span>
          <Button
            v-if="manage"
            variant="ghost"
            icon="edit"
            title="Изменить название группы"
            aria-label="Изменить название группы"
            @click="startEditGroupName"
          />
        </template>
      </div>
    </div>

    <div v-if="chat.universityGroup" ref="queue" tabindex="-1">
      <UniversityQueues
        :university-group-id="chat.universityGroup.id"
        :can-manage="isCurrentUserAdmin"
        :can-join="currentParticipant !== null"
      />
    </div>
    <div ref="users" tabindex="-1" class="flex flex-col gap-3 px-4 py-5 @sm/meta:px-6">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <span class="text-xs font-semibold tracking-wider text-second uppercase">
          Участники ({{ chat.participants.length }})
        </span>
        <button
          v-if="canChangeParticipants"
          type="button"
          class="press flex cursor-pointer items-center gap-1 rounded-full bg-accent/12 px-2.5 py-1 text-xs font-medium text-accent hover:bg-accent/20"
          @click="addParticipantsOpen = true"
        >
          <NavIcon name="plus" :size="14" />
          Добавить
        </button>
      </div>

      <div class="flex flex-col gap-1">
        <div
          v-for="participant in chat.participants"
          :key="participant.id"
          class="flex items-center gap-3 rounded-card px-2.5 py-2.5 transition-colors duration-150"
          :class="canManageParticipants ? 'cursor-context-menu hover:bg-main/5' : ''"
          @contextmenu="handleContextMenu($event, participant)"
        >
          <Avatar
            :label="initials(participant.user)"
            :src="participant.user.avatarUrl"
            :name="fullName(participant.user)"
            size="sm"
            :online="participant.user.isOnline"
          />
          <div class="flex min-w-0 flex-1 flex-col gap-1.5">
            <span
              :title="fullName(participant.user)"
              class="truncate text-[15px] font-medium text-main"
            >
              {{ fullName(participant.user) }}
            </span>
            <span
              class="truncate text-xs"
              :class="
                participant.user.isOnline ? 'text-green-600 dark:text-green-400' : 'text-second'
              "
            >
              {{ presenceLabel(participant.user) }}
            </span>
            <div class="flex flex-wrap gap-1.5">
              <Badge
                v-for="badge in participantBadges(participant.user, participant, isUniversity)"
                :key="badge.label"
                :variant="badge.variant"
                :label="badge.label"
              />
            </div>
          </div>
          <button
            v-if="canManageParticipants"
            type="button"
            class="press pill-idle grid size-8 shrink-0 cursor-pointer place-items-center rounded-input"
            title="Права участника"
            :aria-label="'Права участника — ' + fullName(participant.user)"
            @click="handleContextMenu($event, participant)"
          >
            <NavIcon name="edit" :size="16" />
          </button>
        </div>
      </div>

      <span v-if="canManageParticipants" class="text-xs text-second">
        Чтобы изменить права участника, нажмите на карандаш рядом с его именем
      </span>
    </div>

    <div v-if="canLeave" class="hairline-t mt-auto px-4 py-4 @sm/meta:px-6">
      <button
        type="button"
        class="press flex w-full cursor-pointer items-center justify-center gap-2 rounded-input bg-red-500/10 px-4 py-3 text-sm font-medium text-red-600 ring-1 ring-red-500/20 ring-inset hover:bg-red-500/18 disabled:cursor-not-allowed disabled:opacity-60 dark:text-red-400"
        :disabled="leaving"
        @click="leaveChat"
      >
        <NavIcon name="logout" :size="16" />
        Выйти из чата
      </button>
    </div>

    <div v-if="manage" class="hairline-t mt-auto px-4 py-4 @sm/meta:px-6">
      <button
        type="button"
        class="press flex w-full cursor-pointer items-center justify-center gap-2 rounded-input bg-red-500/10 px-4 py-3 text-sm font-medium text-red-600 ring-1 ring-red-500/20 ring-inset hover:bg-red-500/18 dark:text-red-400"
        @click="emit('delete')"
      >
        <NavIcon name="delete" :size="16" />
        {{ isUniversity ? "Удалить группу" : "Удалить чат" }}
      </button>
    </div>

    <AddParticipantsDialog
      :open="addParticipantsOpen"
      :chat-id="chat.id"
      :existing-user-ids="chat.participants.map((participant) => participant.user.id)"
      @close="addParticipantsOpen = false"
      @added="addParticipantsOpen = false"
    />

    <ContextMenu
      v-if="contextMenu"
      :x="contextMenu.x"
      :y="contextMenu.y"
      class="w-60"
      @close="closeContextMenu"
    >
      <span class="truncate px-3 pt-1.5 pb-2 text-xs font-semibold text-second">
        {{ fullName(contextMenu.participant.user) }}
      </span>

      <button
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-left text-sm text-main hover:bg-main/6"
        @click="handleMenuToggleAdmin"
      >
        {{
          isUniversity
            ? contextMenu.participant.isAdmin
              ? "Снять со старосты"
              : "Назначить старостой"
            : contextMenu.participant.isAdmin
              ? "Разжаловать"
              : "Сделать админом"
        }}
      </button>

      <button
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-left text-sm text-main hover:bg-main/6"
        @click="handleMenuToggleMute"
      >
        {{ contextMenu.participant.isMuted ? "Размутить" : "Замутить" }}
      </button>

      <button
        v-if="canChangeParticipants"
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-left text-sm text-red-600 hover:bg-red-500/12 dark:text-red-400"
        @click="handleMenuRemove"
      >
        Удалить из чата
      </button>
    </ContextMenu>
  </div>
</template>
