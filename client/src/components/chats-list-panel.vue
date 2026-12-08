<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue"
import { storeToRefs } from "pinia"
import { useRouter } from "vue-router"
import {
  useDocumentVisibility,
  useInfiniteScroll,
  useIntervalFn,
  useLocalStorage,
} from "@vueuse/core"
import { useChatStore, hasUnreadMessages, privatePeer, type ChatSummary } from "@/stores/chats"
import { useAuthStore } from "@/stores/auth"
import { useDraftStore } from "@/stores/drafts"
import { shortName, formatTime, chatInitials } from "@/lib/format"
import { messagePreview } from "@/lib/media"
import { pinForLeave } from "@/lib/transition"
import { notificationPermission, requestNotificationPermission } from "@/lib/desktop-notifications"
import { EChatType, type ChatFiltersIn } from "@/graphql/base-types"
import Button from "@/components/button.vue"
import Input from "@/components/input.vue"
import Avatar from "@/components/avatar.vue"
import NavIcon from "@/components/nav-icon.vue"
import CreateGroupChatDialog from "@/components/create-group-chat-dialog.vue"
import CreatePrivateChatDialog from "@/components/create-private-chat-dialog.vue"

const PAGE_SIZE = 30
const REFRESH_INTERVAL = 30_000

const props = defineProps<{
  activeChatId: number | null
  mobileHidden?: boolean
}>()

const emit = defineEmits<{
  select: [chatId: number]
}>()

const router = useRouter()
const chatStore = useChatStore()
const authStore = useAuthStore()
const draftStore = useDraftStore()
const { chats, totalCount } = storeToRefs(chatStore)
const { user: currentUser } = storeToRefs(authStore)

function isUnread(chat: (typeof chats.value)[number]) {
  return currentUser.value !== undefined && hasUnreadMessages(chat, currentUser.value.id)
}

function isPeerOnline(chat: ChatSummary) {
  if (currentUser.value === undefined) {
    return false
  }
  const peer = privatePeer(chat, currentUser.value.id)
  return peer?.user.isOnline ?? false
}

const notificationsBannerDismissed = useLocalStorage("notificationsBannerDismissed", false)
const showNotificationsBanner = computed(
  () => notificationPermission.value === "default" && !notificationsBannerDismissed.value,
)

const createGroupOpen = ref(false)
const createPrivateOpen = ref(false)
const createMenuOpen = ref(false)

function openPrivateChatDialog() {
  createMenuOpen.value = false
  createPrivateOpen.value = true
}

function openGroupChatDialog() {
  createMenuOpen.value = false
  createGroupOpen.value = true
}

function handlePrivateCreated(chatId: number) {
  createPrivateOpen.value = false
  router.push(`/chats/${chatId}`)
}

function handleGroupCreated(chatId: number) {
  createGroupOpen.value = false
  router.push(`/chats/${chatId}`)
}

const scrollContainer = ref<HTMLElement | null>(null)

const searchQuery = ref("")

const typeOptions: { value: EChatType | null; label: string }[] = [
  { value: null, label: "Все" },
  { value: EChatType.Private, label: "Личные" },
  { value: EChatType.Public, label: "Группы" },
  { value: EChatType.University, label: "Университет" },
]

const chatType = ref<EChatType | null>(null)

const filters = computed<ChatFiltersIn | undefined>(() => {
  const trimmed = searchQuery.value.trim()
  if (trimmed === "" && chatType.value === null) {
    return undefined
  }
  return {
    ...(trimmed !== "" ? { searchQuery: trimmed } : {}),
    ...(chatType.value !== null ? { type: chatType.value } : {}),
  }
})

const infiniteScroll = useInfiniteScroll(
  scrollContainer,
  async () => {
    await chatStore.fetchChats(filters.value, PAGE_SIZE, chats.value.length, { append: true })
  },
  {
    distance: 100,
    canLoadMore: () => chats.value.length < totalCount.value,
  },
)

async function refreshChats() {
  await chatStore.fetchChats(filters.value, PAGE_SIZE, 0)
  infiniteScroll.reset()
}

async function syncLoadedChats() {
  try {
    await chatStore.fetchChats(filters.value, Math.max(PAGE_SIZE, chats.value.length), 0)
  } catch {}
}

const { pause, resume } = useIntervalFn(syncLoadedChats, REFRESH_INTERVAL)

watch(useDocumentVisibility(), (state) => {
  if (state === "visible") {
    syncLoadedChats()
    resume()
    return
  }

  pause()
})

onMounted(refreshChats)

watch(filters, refreshChats)

watch(
  () => props.activeChatId,
  (chatId) => {
    if (chatId === null) {
      refreshChats()
    }
  },
)

function lastMessagePreview(chat: (typeof chats.value)[number]) {
  const message = chat.lastMessage
  if (!message) {
    return "Сообщений пока нет"
  }
  return `${shortName(message.user)}: ${messagePreview(message)}`
}
</script>

<template>
  <div
    class="glass h-full w-full shrink-0 flex-col lg:flex lg:w-84 lg:hairline-r"
    :class="mobileHidden ? 'hidden' : 'flex'"
  >
    <div class="hairline-b flex shrink-0 items-center justify-between gap-2 px-5 py-4">
      <h2 class="m-0 text-xl font-semibold tracking-tight text-main">Чаты</h2>

      <div class="relative">
        <Button
          icon="plus"
          title="Новый чат"
          aria-label="Новый чат"
          @click="createMenuOpen = !createMenuOpen"
        />

        <div v-if="createMenuOpen" class="fixed inset-0 z-40" @click="createMenuOpen = false" />

        <div
          v-if="createMenuOpen"
          class="glass-strong hairline shadow-float absolute top-full right-0 z-50 mt-2 flex w-68 origin-top-right animate-pop flex-col gap-1 rounded-card p-2"
        >
          <button
            type="button"
            class="press flex cursor-pointer items-center gap-3 rounded-input px-3 py-2.5 text-left hover:bg-main/5"
            @click="openPrivateChatDialog"
          >
            <span class="chip-accent flex h-9 w-9 shrink-0 items-center justify-center">
              <NavIcon name="users" :size="18" />
            </span>
            <span class="flex min-w-0 flex-col gap-0.5">
              <span class="text-[15px] font-medium text-main">Личный чат</span>
              <span class="truncate text-xs text-second">Найти коллегу и написать ему</span>
            </span>
          </button>

          <button
            type="button"
            class="press flex cursor-pointer items-center gap-3 rounded-input px-3 py-2.5 text-left hover:bg-main/5"
            @click="openGroupChatDialog"
          >
            <span class="chip-accent flex h-9 w-9 shrink-0 items-center justify-center">
              <NavIcon name="chats" :size="18" />
            </span>
            <span class="flex min-w-0 flex-col gap-0.5">
              <span class="text-[15px] font-medium text-main">Групповой чат</span>
              <span class="truncate text-xs text-second">Создать группу с участниками</span>
            </span>
          </button>
        </div>
      </div>
    </div>

    <div
      v-if="showNotificationsBanner"
      class="hairline-b flex shrink-0 items-center gap-3 bg-accent/8 px-4 py-3"
    >
      <span class="chip-accent flex h-9 w-9 shrink-0 items-center justify-center">
        <NavIcon name="bell" :size="18" />
      </span>
      <button
        type="button"
        class="press flex min-w-0 flex-1 cursor-pointer flex-col gap-0.5 text-left"
        @click="requestNotificationPermission"
      >
        <span class="text-sm font-medium text-main">Включить уведомления</span>
        <span class="text-xs text-second">Чтобы не пропускать новые сообщения</span>
      </button>
      <Button
        icon="cancel"
        variant="ghost"
        title="Скрыть"
        aria-label="Скрыть"
        @click="notificationsBannerDismissed = true"
      />
    </div>

    <div class="hairline-b flex shrink-0 flex-col gap-2.5 px-4 py-3">
      <Input v-model="searchQuery" placeholder="Поиск по чатам..." />
      <div class="flex gap-1.5">
        <button
          v-for="option in typeOptions"
          :key="option.label"
          type="button"
          class="press flex-1 cursor-pointer rounded-input px-3 py-1.5 text-sm font-medium"
          :class="chatType === option.value ? 'pill-active' : 'pill-idle'"
          :aria-pressed="chatType === option.value"
          @click="chatType = option.value"
        >
          {{ option.label }}
        </button>
      </div>
    </div>

    <div
      ref="scrollContainer"
      class="relative flex flex-1 flex-col gap-1 overflow-y-auto px-2.5 pt-2.5 pb-[calc(var(--design-nav-offset)+env(safe-area-inset-bottom))] lg:pb-3"
    >
      <TransitionGroup name="row" @before-leave="pinForLeave">
        <button
          v-for="chat in chats"
          :key="chat.id"
          type="button"
          class="press flex w-full cursor-pointer items-center gap-3 rounded-card px-3 py-2.5 text-left"
          :class="chat.id === activeChatId ? 'pill-active' : 'pill-idle'"
          @click="emit('select', chat.id)"
        >
          <Avatar
            :label="chatInitials(chat.title)"
            :src="chat.avatarUrl"
            :name="chat.title"
            :online="isPeerOnline(chat)"
          />

          <div class="flex min-w-0 flex-1 flex-col gap-0.5">
            <div class="flex items-center justify-between gap-2">
              <span
                class="truncate text-[15px] text-main"
                :class="isUnread(chat) ? 'font-semibold' : 'font-medium'"
              >
                {{ chat.title }}
              </span>
              <span v-if="chat.lastMessage" class="shrink-0 text-xs text-second/80">
                {{ formatTime(chat.lastMessage.createdAt) }}
              </span>
            </div>
            <div class="flex items-center justify-between gap-2">
              <span
                class="truncate text-sm"
                :class="isUnread(chat) ? 'font-medium text-main' : 'text-second'"
              >
                <template v-if="draftStore.getDraft(chat.id)">
                  <span class="text-accent">Черновик:</span> {{ draftStore.getDraft(chat.id) }}
                </template>
                <template v-else>{{ lastMessagePreview(chat) }}</template>
              </span>
              <span
                v-if="isUnread(chat)"
                class="glow-accent h-2 w-2 shrink-0 rounded-full bg-accent"
              />
            </div>
          </div>
        </button>
      </TransitionGroup>

      <div v-if="chats.length === 0" class="px-5 py-8 text-center text-sm text-second">
        {{ filters === undefined ? "Чатов пока нет" : "Ничего не найдено" }}
      </div>

      <Transition name="fade">
        <div v-if="infiniteScroll.isLoading.value" class="py-4 text-center text-sm text-second">
          Загрузка...
        </div>
      </Transition>
    </div>

    <CreatePrivateChatDialog
      :open="createPrivateOpen"
      @close="createPrivateOpen = false"
      @created="handlePrivateCreated"
    />

    <CreateGroupChatDialog
      :open="createGroupOpen"
      @close="createGroupOpen = false"
      @created="handleGroupCreated"
    />
  </div>
</template>
