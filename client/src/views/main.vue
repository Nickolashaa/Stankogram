<script setup lang="ts">
import { computed, onMounted, onUnmounted } from "vue"
import { useRoute, useRouter } from "vue-router"
import { useTitle } from "@vueuse/core"
import { wsClient } from "@/api"
import { useAuthStore } from "@/stores/auth"
import { useChatStore } from "@/stores/chats"
import { useMessageStore } from "@/stores/messages"
import { useQueueStore } from "@/stores/queues"
import {
  useEventsSubscription,
  type EventsSubscription,
} from "@/graphql/subscriptions/events.generated"
import { EChatType } from "@/graphql/base-types"
import { notify } from "@/lib/notify"
import { shortName } from "@/lib/format"
import { messagePreview } from "@/lib/media"
import {
  isPageInactive,
  playMessageSound,
  showDesktopNotification,
} from "@/lib/desktop-notifications"
import AppNav from "@/components/app-nav.vue"

const CHATS_PAGE_SIZE = 30

const route = useRoute()
const router = useRouter()
const isChatsRoute = computed(() => route.path.startsWith("/chats"))

const authStore = useAuthStore()
const chatStore = useChatStore()
const messageStore = useMessageStore()
const queueStore = useQueueStore()

onMounted(() => {
  if (chatStore.chats.length === 0) {
    chatStore.fetchChats(undefined, CHATS_PAGE_SIZE, 0)
  }
})

function handleRemoveParticipant(chatId: number, userId: number) {
  const isSelf = userId === authStore.user?.id
  const chatType = chatStore.chats.find((chat) => chat.id === chatId)?.type
  const isPrivate = chatType === EChatType.Private

  chatStore.handleRemoveParticipant(chatId, userId)

  if (isSelf && chatType === EChatType.University) {
    void authStore.fetchUser()
  }

  if ((!isSelf && !isPrivate) || Number(route.params.chatId) !== chatId) {
    return
  }

  notify.info(isSelf ? "Вас удалили из чата" : "Чат удалён")
  router.push("/chats")
}

useTitle(() => (chatStore.unreadCount > 0 ? `(${chatStore.unreadCount}) Stankogram` : "Stankogram"))

type CreatedMessage = Extract<
  EventsSubscription["events"],
  { __typename: "CreateMessage" }
>["message"]

function alertAboutMessage(message: CreatedMessage) {
  if (message.user.id === authStore.user?.id || !isPageInactive()) {
    return
  }

  const chat = chatStore.chats.find((item) => item.id === message.chat.id)
  const sender = shortName(message.user)
  const isPrivate = chat === undefined || chat.type === EChatType.Private

  playMessageSound()
  showDesktopNotification({
    title: isPrivate ? sender : chat.title,
    body: isPrivate ? messagePreview(message) : `${sender}: ${messagePreview(message)}`,
    icon: isPrivate ? message.user.avatarUrl : chat.avatarUrl,
    tag: `chat-${message.chat.id}`,
    onClick: () => router.push(`/chats/${message.chat.id}`),
  })
}

const { onResult } = useEventsSubscription({ fetchPolicy: "no-cache" })

const stopReconnect = wsClient.on("connected", (_socket, _payload, retry) => {
  if (!retry) return
  void chatStore.resync()
  const id = messageStore.chatId
  void messageStore.resync().catch((error: unknown) => {
    if (id !== messageStore.chatId) return
    if (error instanceof Error && error.message.includes("User is not chat participant")) {
      messageStore.openChat(null)
      void router.replace("/chats")
      return
    }
    notify.error("Не удалось обновить историю чата")
  })
  const group = authStore.user?.universityGroup
  if (group && queueStore.queuesByGroup[group.id]) void queueStore.fetchQueues(group.id)
})
onUnmounted(stopReconnect)

onResult(({ data }) => {
  if (!data) {
    return
  }

  const event = data.events

  switch (event.__typename) {
    case "ChatServiceMessage":
      chatStore.handleServiceMessage(event)
      void messageStore.handleServiceMessage(event)
      break
    case "CreateMessage":
      chatStore.handleCreateMessage(event.message)
      messageStore.handleCreateMessage(event.message)
      alertAboutMessage(event.message)
      break
    case "UpdateMessage":
      chatStore.handleUpdateMessage(event.message)
      messageStore.handleUpdateMessage(event.message)
      break
    case "DeleteMessage":
      chatStore.handleDeleteMessage(event.message)
      messageStore.handleDeleteMessage(event.message)
      break
    case "AddChatParticipant":
      if (
        event.participant.user.id === authStore.user?.id &&
        event.participant.user.universityGroup?.id !== authStore.user?.universityGroup?.id
      ) {
        void authStore.fetchUser()
      }
      chatStore.handleAddParticipant(event.chatId, event.participant)
      break
    case "RemoveChatParticipant":
      handleRemoveParticipant(event.chatId, event.userId)
      break
    case "CreateQueue":
    case "UpdateQueue":
      queueStore.handleUpsertQueue(event.queue)
      break
    case "DeleteQueue":
      queueStore.handleDeleteQueue(event.queue)
      break
    case "UpdateRollCall":
      messageStore.handleUpdateRollCall(event.rollCall)
      break
  }
})
</script>

<template>
  <div class="flex h-dvh">
    <AppNav />
    <div
      class="min-w-0 flex-1 overflow-y-auto"
      :class="
        isChatsRoute
          ? ''
          : 'mb-[calc(var(--design-nav-offset)+env(safe-area-inset-bottom))] lg:mb-0'
      "
    >
      <RouterView />
    </div>
  </div>
</template>
