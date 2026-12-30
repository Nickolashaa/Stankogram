import { defineStore } from "pinia"
import { computed, ref, type Ref } from "vue"
import { apolloClient } from "@/api"
import { mutateWithFile } from "@/api/upload"
import { prepareAvatar } from "@/lib/media"
import { useAuthStore } from "@/stores/auth"
import { CreatePrivateChatDocument } from "@/graphql/mutations/chats/create-private-chat.generated"
import { CreatePublicChatDocument } from "@/graphql/mutations/chats/create-public-chat.generated"
import { CreateUniversityChatDocument } from "@/graphql/mutations/chats/create-university-chat.generated"
import { UpdateUniversityGroupDocument } from "@/graphql/mutations/universities/update-university-group.generated"
import { UpdateChatDocument } from "@/graphql/mutations/chats/update-chat.generated"
import { AddParticipantToChatDocument } from "@/graphql/mutations/chats/add-participant-to-chat.generated"
import { RemoveParticipantFromChatDocument } from "@/graphql/mutations/chats/remove-participant-from-chat.generated"
import { LeaveChatDocument } from "@/graphql/mutations/chats/leave-chat.generated"
import { DeleteChatDocument } from "@/graphql/mutations/chats/delete-chat.generated"
import { UpdateChatParticipantPermissionsDocument } from "@/graphql/mutations/chats/update-chat-participant-permissions.generated"
import {
  ChatAvatarUpdateDocument,
  type ChatAvatarUpdateMutation,
} from "@/graphql/mutations/chats/chat-avatar-update.generated"
import { ChatAvatarDeleteDocument } from "@/graphql/mutations/chats/chat-avatar-delete.generated"
import { MarkChatReadDocument } from "@/graphql/mutations/chats/mark-chat-read.generated"
import { MeChatsDocument } from "@/graphql/queries/chats/me-chats.generated"
import { ChatsDocument } from "@/graphql/queries/chats/chats.generated"
import type { ChatFieldsFragment } from "@/graphql/fragments/chats.generated"
import type { UserFieldsFragment } from "@/graphql/fragments/auth.generated"
import type {
  MessageFieldsFragment,
  ServiceFieldsFragment,
} from "@/graphql/fragments/messages.generated"
import { EChatType, EServiceKind, type ChatFiltersIn } from "@/graphql/base-types"

const RESYNC_PAGE_SIZE = 30

export type ChatParticipantItem = {
  id: number
  isAdmin: boolean
  isMuted: boolean
  lastReadAt: string | null
  user: UserFieldsFragment
}

export type ChatSummary = ChatFieldsFragment & {
  participants: ChatParticipantItem[]
  lastMessage: (MessageFieldsFragment & { user: UserFieldsFragment }) | null
}

export function hasUnreadMessages(chat: ChatSummary, currentUserId: number): boolean {
  if (chat.lastMessage === null || chat.lastMessage.user.id === currentUserId) {
    return false
  }
  const participant = chat.participants.find((item) => item.user.id === currentUserId)
  if (participant === undefined) {
    return false
  }
  if (participant.lastReadAt === null) {
    return true
  }
  return new Date(chat.lastMessage.createdAt) > new Date(participant.lastReadAt)
}

export function universityChatErrorText(error: unknown): string | null {
  const message = error instanceof Error ? error.message : ""
  if (message.startsWith("University group") && message.endsWith("already exists")) {
    return "Группа с таким названием уже существует"
  }
  return null
}

export function privatePeer(chat: ChatSummary, currentUserId: number): ChatParticipantItem | null {
  if (chat.type !== EChatType.Private) {
    return null
  }
  return (
    chat.participants.find((item) => item.user.id !== currentUserId) ?? chat.participants[0] ?? null
  )
}

export const useChatStore = defineStore("chats", () => {
  const authStore = useAuthStore()

  const chats = ref<ChatSummary[]>([])
  const totalCount = ref(0)
  const activeFilters = ref<ChatFiltersIn | undefined>(undefined)

  const unreadCount = computed(() => {
    const currentUser = authStore.user
    if (currentUser === undefined) {
      return 0
    }
    return chats.value.filter((chat) => hasUnreadMessages(chat, currentUser.id)).length
  })

  const hasUnread = computed(() => unreadCount.value > 0)

  const adminChats = ref<ChatSummary[]>([])
  const adminTotalCount = ref(0)

  async function fetchChats(
    filters: ChatFiltersIn | undefined,
    limit: number,
    offset: number,
    options: { append?: boolean } = {},
  ) {
    const { data } = await apolloClient.query({
      query: MeChatsDocument,
      variables: { filters, pagination: { limit, offset } },
      fetchPolicy: "network-only",
    })

    if (data.meChats.__typename !== "ChatsMeta") {
      return
    }

    chats.value = options.append ? [...chats.value, ...data.meChats.chats] : data.meChats.chats
    totalCount.value = data.meChats.count
    activeFilters.value = filters
  }

  async function fetchAdminChats(
    filters: ChatFiltersIn | undefined,
    limit: number,
    offset: number,
    options: { append?: boolean } = {},
  ) {
    const { data } = await apolloClient.query({
      query: ChatsDocument,
      variables: { filters, pagination: { limit, offset } },
      fetchPolicy: "network-only",
    })

    adminChats.value = options.append
      ? [...adminChats.value, ...data.chats.chats]
      : data.chats.chats
    adminTotalCount.value = data.chats.count
  }

  async function startPrivateChat(participantId: number): Promise<number> {
    const { data } = await apolloClient.mutate({
      mutation: CreatePrivateChatDocument,
      variables: { input: { participantId } },
    })

    const result = data?.createPrivateChat

    if (result?.__typename === "Chat") {
      if (!chats.value.some((item) => item.id === result.id)) {
        chats.value = [result, ...chats.value]
        totalCount.value += 1
      }
      return result.id
    }

    if (result?.__typename === "ObjectAlreadyExistsError") {
      const existing = await apolloClient.query({
        query: MeChatsDocument,
        variables: { filters: { type: EChatType.Private }, pagination: { limit: 100, offset: 0 } },
        fetchPolicy: "network-only",
      })
      const existingMeChats = existing.data.meChats
      if (existingMeChats.__typename === "ChatsMeta") {
        const found = existingMeChats.chats.find((chat: ChatSummary) =>
          chat.participants.some((participant) => participant.user.id === participantId),
        )
        if (found) {
          return found.id
        }
      }
    }

    throw new Error(result?.message ?? "Failed to start chat")
  }

  function patchChatIn(list: Ref<ChatSummary[]>, chatId: number, patch: Partial<ChatSummary>) {
    const index = list.value.findIndex((chat) => chat.id === chatId)
    const current = list.value[index]
    if (current === undefined) {
      return
    }
    const rest = [...list.value]
    rest[index] = { ...current, ...patch }
    list.value = rest
  }

  function patchChat(chatId: number, patch: Partial<ChatSummary>) {
    patchChatIn(chats, chatId, patch)
    patchChatIn(adminChats, chatId, patch)
  }

  function patchParticipantIn(
    list: Ref<ChatSummary[]>,
    chatId: number,
    participant: ChatParticipantItem,
  ) {
    const chat = list.value.find((item) => item.id === chatId)
    if (chat === undefined) {
      return
    }
    const index = chat.participants.findIndex((item) => item.user.id === participant.user.id)
    const participants =
      index === -1
        ? [...chat.participants, participant]
        : chat.participants.map((item, i) => (i === index ? participant : item))
    patchChatIn(list, chatId, { participants })
  }

  function patchParticipant(chatId: number, participant: ChatParticipantItem) {
    patchParticipantIn(chats, chatId, participant)
    patchParticipantIn(adminChats, chatId, participant)
  }

  function removeChatIn(list: Ref<ChatSummary[]>, total: Ref<number>, chatId: number) {
    if (!list.value.some((chat) => chat.id === chatId)) {
      return
    }
    list.value = list.value.filter((chat) => chat.id !== chatId)
    total.value = Math.max(0, total.value - 1)
  }

  function removeParticipantIn(list: Ref<ChatSummary[]>, chatId: number, userId: number) {
    const chat = list.value.find((item) => item.id === chatId)
    if (chat === undefined) {
      return
    }
    patchChatIn(list, chatId, {
      participants: chat.participants.filter((p) => p.user.id !== userId),
    })
  }

  async function createGroupChat(title: string, participantIds: number[]): Promise<number> {
    const { data } = await apolloClient.mutate({
      mutation: CreatePublicChatDocument,
      variables: { input: { title, participantIds } },
    })

    const result = data?.createPublicChat

    if (result?.__typename === "Chat") {
      chats.value = [result, ...chats.value]
      totalCount.value += 1
      return result.id
    }

    throw new Error(result?.message ?? "Failed to create chat")
  }

  async function createUniversityChat(
    title: string,
    universityGroupTitle: string,
  ): Promise<number> {
    const { data } = await apolloClient.mutate({
      mutation: CreateUniversityChatDocument,
      variables: { input: { title, universityGroupTitle } },
    })

    const result = data?.createUniversityChat

    if (result?.__typename === "Chat") {
      adminChats.value = [{ ...result, lastMessage: null }, ...adminChats.value]
      adminTotalCount.value += 1
      return result.id
    }

    throw new Error(result?.message ?? "Failed to create university chat")
  }

  async function updateUniversityGroup(universityGroupId: number, title: string) {
    const { data } = await apolloClient.mutate({
      mutation: UpdateUniversityGroupDocument,
      variables: { id: universityGroupId, title },
    })

    const result = data?.updateUniversityGroup

    if (result?.__typename !== "UniversityGroup") {
      throw new Error(result?.message ?? "Failed to update university group")
    }

    const universityGroup = { id: result.id, title: result.title }
    for (const list of [chats, adminChats]) {
      for (const chat of list.value) {
        if (chat.universityGroup?.id === universityGroupId) {
          patchChatIn(list, chat.id, { universityGroup })
        }
      }
    }
  }

  async function updateChatTitle(chatId: number, title: string) {
    const { data } = await apolloClient.mutate({
      mutation: UpdateChatDocument,
      variables: { chatId, input: { title } },
    })

    const result = data?.updateChat

    if (result?.__typename !== "Chat") {
      throw new Error(result?.message ?? "Failed to update chat")
    }

    patchChat(chatId, { title: result.title })
  }

  async function updateChatAvatar(chatId: number, file: File) {
    const data = await mutateWithFile<ChatAvatarUpdateMutation>(
      ChatAvatarUpdateDocument,
      await prepareAvatar(file),
      { chatId },
    )

    const result = data.chatAvatarUpdate

    if (result.__typename !== "Chat") {
      throw new Error(result.message)
    }

    patchChat(chatId, { avatarUrl: result.avatarUrl })
  }

  async function deleteChatAvatar(chatId: number) {
    const { data } = await apolloClient.mutate({
      mutation: ChatAvatarDeleteDocument,
      variables: { chatId },
    })

    const result = data?.chatAvatarDelete

    if (result?.__typename !== "Chat") {
      throw new Error(result?.message ?? "Не удалось удалить фото")
    }

    patchChat(chatId, { avatarUrl: result.avatarUrl })
  }

  async function addParticipant(chatId: number, userId: number) {
    const { data } = await apolloClient.mutate({
      mutation: AddParticipantToChatDocument,
      variables: { input: { chatId, userId, isAdmin: false, isMuted: false } },
    })

    const result = data?.addParticipantToChat

    if (result?.__typename !== "ChatParticipant") {
      throw new Error(result?.message ?? "Failed to add participant")
    }

    patchParticipant(chatId, result)
  }

  async function removeParticipant(chatId: number, userId: number) {
    await apolloClient.mutate({
      mutation: RemoveParticipantFromChatDocument,
      variables: { chatId, userId },
    })

    removeParticipantIn(chats, chatId, userId)
    removeParticipantIn(adminChats, chatId, userId)
  }

  async function leaveChat(chatId: number) {
    const { data } = await apolloClient.mutate({
      mutation: LeaveChatDocument,
      variables: { chatId },
    })

    const result = data?.leaveChat

    if (result?.__typename !== "Chat") {
      throw new Error(result?.message ?? "Failed to leave chat")
    }

    removeChatIn(chats, totalCount, chatId)

    const currentUser = authStore.user
    if (currentUser !== undefined) {
      removeParticipantIn(adminChats, chatId, currentUser.id)
    }
  }

  async function deleteChat(chatId: number) {
    const { data } = await apolloClient.mutate({
      mutation: DeleteChatDocument,
      variables: { chatId },
    })

    const result = data?.deleteChat

    if (result?.__typename !== "Chat") {
      throw new Error(result?.message ?? "Failed to delete chat")
    }

    removeChatIn(adminChats, adminTotalCount, chatId)
    removeChatIn(chats, totalCount, chatId)
  }

  async function setParticipantPermissions(
    chatId: number,
    userId: number,
    isAdmin: boolean,
    isMuted: boolean,
  ) {
    const { data } = await apolloClient.mutate({
      mutation: UpdateChatParticipantPermissionsDocument,
      variables: { input: { chatId, userId, isAdmin, isMuted } },
    })

    const result = data?.updateChatParticipantPermissions

    if (result?.__typename !== "ChatParticipant") {
      throw new Error(result?.message ?? "Failed to update participant")
    }

    patchParticipant(chatId, result)
  }

  async function markChatRead(chatId: number) {
    const currentUserId = authStore.user?.id
    const local = chats.value
      .find((chat) => chat.id === chatId)
      ?.participants.find((item) => item.user.id === currentUserId)

    if (local !== undefined) {
      patchParticipant(chatId, { ...local, lastReadAt: new Date().toISOString() })
    }

    const { data } = await apolloClient.mutate({
      mutation: MarkChatReadDocument,
      variables: { chatId },
    })

    const result = data?.markChatRead

    if (result?.__typename !== "ChatParticipant") {
      return
    }

    patchParticipant(chatId, result)
  }

  function handleAddParticipant(chatId: number, participant: ChatParticipantItem) {
    patchParticipantIn(adminChats, chatId, participant)

    if (participant.user.id === authStore.user?.id) {
      fetchChats(activeFilters.value, RESYNC_PAGE_SIZE, 0)
      return
    }

    patchParticipantIn(chats, chatId, participant)
  }

  function handleRemoveParticipant(chatId: number, userId: number) {
    const chat = chats.value.find((item) => item.id === chatId)

    removeParticipantIn(adminChats, chatId, userId)

    if (userId === authStore.user?.id || chat?.type === EChatType.Private) {
      removeChatIn(chats, totalCount, chatId)
      return
    }

    removeParticipantIn(chats, chatId, userId)
  }

  function resync() {
    return fetchChats(activeFilters.value, Math.max(RESYNC_PAGE_SIZE, chats.value.length), 0)
  }

  function handleServiceMessage(event: ServiceFieldsFragment) {
    const { chatId, kind, targetId, title } = event
    const chat = chats.value.find((item) => item.id === chatId)
    if (!chat) return
    const participant = chat.participants.find((item) => item.user.id === targetId)
    switch (kind) {
      case EServiceKind.ChatRenamed:
        if (title !== null) patchChat(chatId, { title })
        break
      case EServiceKind.GroupRenamed:
        if (title !== null && chat.universityGroup) {
          patchChat(chatId, { universityGroup: { ...chat.universityGroup, title } })
          if (authStore.user?.universityGroup?.id === chat.universityGroup.id)
            void authStore.fetchUser()
        }
        break
      case EServiceKind.AvatarDeleted:
        patchChat(chatId, { avatarUrl: null })
        break
      case EServiceKind.AvatarChanged:
      case EServiceKind.AccountDeleted:
        void resync()
        break
      case EServiceKind.Muted:
      case EServiceKind.Unmuted:
        if (participant)
          patchParticipant(chatId, { ...participant, isMuted: kind === EServiceKind.Muted })
        break
      case EServiceKind.AdminTransferred:
      case EServiceKind.HeadGranted:
      case EServiceKind.HeadRevoked:
      case EServiceKind.AdminGranted:
      case EServiceKind.AdminRevoked:
        if (participant)
          patchParticipant(chatId, {
            ...participant,
            isAdmin: kind !== EServiceKind.HeadRevoked && kind !== EServiceKind.AdminRevoked,
          })
    }
  }

  function handleCreateMessage(
    message: MessageFieldsFragment & { user: UserFieldsFragment; chat: { id: number } },
  ) {
    const index = chats.value.findIndex((chat) => chat.id === message.chat.id)

    if (index === -1) {
      fetchChats(activeFilters.value, RESYNC_PAGE_SIZE, 0)
      return
    }

    const current = chats.value[index]
    if (current === undefined) {
      return
    }

    const updated: ChatSummary = { ...current, lastMessage: message }
    const rest = [...chats.value]
    rest.splice(index, 1)
    chats.value = [updated, ...rest]
  }

  function patchLastMessageIn(
    list: Ref<ChatSummary[]>,
    chatId: number,
    messageId: number,
    lastMessage: ChatSummary["lastMessage"],
  ) {
    const chat = list.value.find((item) => item.id === chatId)
    if (chat === undefined || chat.lastMessage?.id !== messageId) {
      return
    }
    patchChatIn(list, chatId, { lastMessage })
  }

  function handleUpdateMessage(
    message: MessageFieldsFragment & { user: UserFieldsFragment; chat: { id: number } },
  ) {
    patchLastMessageIn(chats, message.chat.id, message.id, message)
    patchLastMessageIn(adminChats, message.chat.id, message.id, message)
  }

  function handleDeleteMessage(message: { id: number; chat: { id: number } }) {
    const current = chats.value.find((chat) => chat.id === message.chat.id)
    if (current?.lastMessage?.id === message.id) {
      fetchChats(activeFilters.value, RESYNC_PAGE_SIZE, 0)
    }
    patchLastMessageIn(adminChats, message.chat.id, message.id, null)
  }

  return {
    chats,
    totalCount,
    hasUnread,
    unreadCount,
    adminChats,
    adminTotalCount,
    fetchChats,
    fetchAdminChats,
    startPrivateChat,
    createGroupChat,
    updateChatTitle,
    updateChatAvatar,
    deleteChatAvatar,
    addParticipant,
    removeParticipant,
    leaveChat,
    deleteChat,
    createUniversityChat,
    updateUniversityGroup,
    setParticipantPermissions,
    markChatRead,
    handleAddParticipant,
    handleRemoveParticipant,
    handleServiceMessage,
    resync,
    handleCreateMessage,
    handleUpdateMessage,
    handleDeleteMessage,
  }
})
