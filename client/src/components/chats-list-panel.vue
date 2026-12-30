<script setup lang="ts">
import CollapsiblePanel from "@/components/collapsible-panel.vue"
import { computed, onMounted, ref, watch } from "vue"
import { storeToRefs } from "pinia"
import { useRouter } from "vue-router"
import {
  onClickOutside,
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
import type { ChatFiltersIn } from "@/graphql/base-types"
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
const createMenu = ref<HTMLElement>()
onClickOutside(createMenu, () => {
  createMenuOpen.value = false
})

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

const filters = computed<ChatFiltersIn | undefined>(() => {
  const trimmed = searchQuery.value.trim()
  return trimmed ? { searchQuery: trimmed } : undefined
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
  <CollapsiblePanel
    panel="chats"
    label="Список чатов"
    :keep-open="activeChatId === null || createMenuOpen || createPrivateOpen || createGroupOpen"
    v-slot="{ expanded }"
  >
    <div
      class="max-lg:glass min-h-0 max-lg:overflow-y-auto max-lg:mb-[calc(var(--design-nav-offset)+env(safe-area-inset-bottom))] w-full flex-1 flex-col lg:flex"
      :class="mobileHidden ? 'hidden' : 'flex'"
    >
      <div
        class="hairline-b relative flex min-h-16 shrink-0 flex-wrap lg:flex-nowrap items-center justify-between gap-2 px-2.5 py-2"
        @keydown.esc="createMenuOpen = false"
      >
        <h2 class="m-0 text-xl font-semibold tracking-tight text-main lg:hidden">Чаты</h2>

        <div ref="createMenu" class="shrink-0">
          <Button
            icon="plus"
            title="Новый чат"
            :aria-expanded="createMenuOpen"
            aria-label="Новый чат"
            @click="createMenuOpen = !createMenuOpen"
          />

          <div
            v-if="createMenuOpen"
            class="bg-card hairline shadow-float absolute top-15 right-2.5 lg:right-auto lg:left-2.5 z-50 flex w-[calc(100%-1.25rem)] max-w-68 max-h-[calc(100dvh-10rem)] lg:max-h-[calc(100dvh-8rem)] overflow-y-auto origin-top-right lg:origin-top-left animate-pop flex-col gap-1 rounded-card p-2"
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
        <div v-show="expanded" class="min-w-0 w-full lg:flex-1">
          <Input v-model="searchQuery" placeholder="Поиск по чатам..." />
        </div>
      </div>

      <div
        v-if="showNotificationsBanner"
        class="hairline-b flex shrink-0 items-center gap-2 bg-accent/8 px-3 py-3 lg:h-16"
      >
        <button
          type="button"
          aria-label="Включить уведомления"
          title="Включить уведомления"
          class="press flex min-w-0 flex-1 cursor-pointer items-center gap-2 text-left"
          @click="requestNotificationPermission"
        >
          <span class="chip-accent flex h-9 w-9 shrink-0 items-center justify-center">
            <NavIcon name="bell" :size="18" />
          </span>
          <span v-show="expanded">
            <span class="block text-sm font-medium text-main">Включить уведомления</span>
            <span class="block text-xs text-second lg:hidden"
              >Чтобы не пропускать новые сообщения</span
            >
          </span>
        </button>
        <Button
          v-show="expanded"
          icon="cancel"
          variant="ghost"
          title="Скрыть"
          aria-label="Скрыть"
          @click="notificationsBannerDismissed = true"
        />
      </div>

      <div
        ref="scrollContainer"
        class="relative flex min-h-28 flex-1 flex-col gap-1 overflow-y-auto px-1 pt-2.5 pb-3"
      >
        <TransitionGroup name="row" @before-leave="pinForLeave">
          <button
            v-for="chat in chats"
            :key="chat.id"
            type="button"
            :title="chat.title"
            :aria-label="chat.title"
            class="press relative flex w-full shrink-0 cursor-pointer items-center gap-3 rounded-card px-1.5 py-2.5 text-left"
            :class="chat.id === activeChatId ? 'pill-active' : 'pill-idle'"
            @click="emit('select', chat.id)"
          >
            <Avatar
              :label="chatInitials(chat.title)"
              :src="chat.avatarUrl"
              :name="chat.title"
              :zoom="expanded"
              :online="isPeerOnline(chat)"
            />

            <span
              v-if="!expanded && isUnread(chat)"
              class="absolute top-2 right-1 h-2.5 w-2.5 rounded-full bg-accent ring-2 ring-card"
            />
            <div v-show="expanded" class="flex min-w-0 flex-1 flex-col gap-0.5">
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

        <div
          v-if="expanded && chats.length === 0"
          class="px-5 py-8 text-center text-sm text-second"
        >
          {{ filters === undefined ? "Чатов пока нет" : "Ничего не найдено" }}
        </div>

        <Transition name="fade">
          <div
            v-if="expanded && infiniteScroll.isLoading.value"
            class="py-4 text-center text-sm text-second"
          >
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
  </CollapsiblePanel>
</template>
