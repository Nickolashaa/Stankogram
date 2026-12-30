import { defineStore } from "pinia"
import { ref } from "vue"
import { apolloClient } from "@/api"
import { CreateMessageDocument } from "@/graphql/mutations/messages/create-message.generated"
import { UpdateMessageDocument } from "@/graphql/mutations/messages/update-message.generated"
import { DeleteMessageDocument } from "@/graphql/mutations/messages/delete-message.generated"
import { CreateAttachmentUploadDocument } from "@/graphql/mutations/attachments/create-attachment-upload.generated"
import {
  ChatHistoryDocument,
  type ChatHistoryQuery,
} from "@/graphql/queries/messages/chat-history.generated"
import {
  PinMessageDocument,
  UnpinMessageDocument,
} from "@/graphql/mutations/messages/pin-message.generated"
import { EServiceKind } from "@/graphql/base-types"
import {
  PinnedMessagesDocument,
  type PinnedMessagesQuery,
} from "@/graphql/queries/messages/messages.generated"
import { MessagePositionDocument } from "@/graphql/queries/messages/message-position.generated"
import {
  MarkRollCallDocument,
  type RollCallFieldsFragment,
} from "@/graphql/mutations/roll-calls/mark-roll-call.generated"
import { UnmarkRollCallDocument } from "@/graphql/mutations/roll-calls/unmark-roll-call.generated"
import type {
  MessageFieldsFragment,
  ServiceFieldsFragment,
} from "@/graphql/fragments/messages.generated"
import type { UserFieldsFragment } from "@/graphql/fragments/auth.generated"
import { probeMedia } from "@/lib/media"

export type MessageItem = MessageFieldsFragment & {
  user: UserFieldsFragment
  rollCall?: RollCallFieldsFragment | null
}

export type PinnedMessage = PinnedMessagesQuery["messages"]["messages"][number]

export type HistoryItem = (MessageItem & { __typename: "Message" }) | ServiceFieldsFragment

async function putFile(url: string, body: Blob, contentType: string) {
  const response = await fetch(url, {
    method: "PUT",
    body,
    credentials: "omit",
    headers: { "Content-Type": contentType },
  })

  if (!response.ok) {
    throw new Error("Не удалось загрузить файл")
  }
}

export const useMessageStore = defineStore("messages", () => {
  const chatId = ref<number | null>(null)
  const messages = ref<HistoryItem[]>([])
  const pins = ref<PinnedMessage[]>([])
  const totalCount = ref(0)
  let historyRequest = 0
  let pinsRequest = 0
  let revision = 0
  let previewRevision = 0
  const deletedIds = new Set<number>()

  function openChat(id: number | null) {
    historyRequest++
    pinsRequest++
    deletedIds.clear()
    chatId.value = id
    messages.value = []
    pins.value = []
    totalCount.value = 0
  }

  async function fetchMessages(limit: number, append = false) {
    const id = chatId.value
    if (id === null) return
    const request = ++historyRequest
    // A live insert or deletion changes offsets while a page is in flight.
    while (request === historyRequest) {
      const version = revision
      const offset = append ? messages.value.length : 0
      const { data } = await apolloClient.query<ChatHistoryQuery>({
        query: ChatHistoryDocument,
        variables: { chatId: id, pagination: { limit, offset } },
        fetchPolicy: "no-cache",
      })
      if (request !== historyRequest) return
      if (version !== revision) continue
      const { items, count } = data.chatHistory
      const existing = new Set(append ? messages.value.map((item) => item.id) : [])
      messages.value = append
        ? [...messages.value, ...items.filter((item) => !existing.has(item.id))]
        : items
      totalCount.value = count
      return
    }
  }

  async function fetchPins(): Promise<void> {
    const id = chatId.value
    if (id === null) return
    const request = ++pinsRequest
    const version = previewRevision
    const { data } = await apolloClient.query<PinnedMessagesQuery>({
      query: PinnedMessagesDocument,
      variables: { chatId: id },
      fetchPolicy: "no-cache",
      context: { queryDeduplication: false },
    })
    if (request !== pinsRequest) return
    if (version !== previewRevision) return fetchPins()
    pins.value = data.messages.messages
    const dates = new Map(pins.value.map((item) => [item.id, item.pinnedAt]))
    messages.value = messages.value.map((item) =>
      item.__typename === "Message" ? { ...item, pinnedAt: dates.get(item.id) ?? null } : item,
    )
  }

  async function setPinned(messageId: number, pinned: boolean) {
    const id = chatId.value
    const mutation = pinned ? PinMessageDocument : UnpinMessageDocument
    await apolloClient.mutate({ mutation, variables: { messageId } })
    if (id === chatId.value) await fetchPins()
  }

  async function resync() {
    await Promise.all([fetchMessages(Math.max(30, messages.value.length)), fetchPins()])
  }

  async function fetchMessagePosition(messageId: number) {
    const { data } = await apolloClient.query({
      query: MessagePositionDocument,
      variables: { messageId },
      fetchPolicy: "network-only",
    })

    return data.messagePosition
  }

  async function uploadAttachment(chatId: number, file: File): Promise<number> {
    const probed = await probeMedia(file)

    const { data } = await apolloClient.mutate({
      mutation: CreateAttachmentUploadDocument,
      variables: {
        input: {
          chatId,
          name: file.name,
          contentType: probed.contentType,
          size: file.size,
          width: probed.width,
          height: probed.height,
          durationMs: probed.durationMs,
        },
      },
    })

    const result = data?.createAttachmentUpload

    if (result?.__typename !== "AttachmentUpload") {
      throw new Error(result?.message ?? "Не удалось подготовить загрузку")
    }

    await putFile(result.uploadUrl, file, result.attachment.contentType)

    if (probed.thumbnail !== null && result.thumbnailUploadUrl !== null) {
      await putFile(result.thumbnailUploadUrl, probed.thumbnail, "image/jpeg")
    }

    return result.attachment.id
  }

  async function sendMessage(
    text: string,
    mentionedUserIds: number[],
    replyToMessageId: number | null = null,
    attachmentIds: number[] = [],
    rollCallDeadline: string | null = null,
  ) {
    if (chatId.value === null) {
      return
    }

    const { data } = await apolloClient.mutate({
      mutation: CreateMessageDocument,
      variables: {
        input: {
          chatId: chatId.value,
          text,
          mentionedUserIds,
          replyToMessageId,
          attachmentIds,
          rollCallDeadline,
        },
      },
    })

    if (data === undefined || data === null || data.createMessage.__typename !== "Message") {
      throw new Error(data?.createMessage.message ?? "Failed to send message")
    }
  }

  async function updateMessage(messageId: number, text: string, mentionedUserIds: number[]) {
    const { data } = await apolloClient.mutate({
      mutation: UpdateMessageDocument,
      variables: { messageId, input: { text, mentionedUserIds } },
    })

    if (data === undefined || data === null || data.updateMessage.__typename !== "Message") {
      throw new Error(data?.updateMessage.message ?? "Failed to update message")
    }
  }

  async function deleteMessage(messageId: number) {
    const { data } = await apolloClient.mutate({
      mutation: DeleteMessageDocument,
      variables: { messageId },
    })

    if (data === undefined || data === null || data.deleteMessage.__typename !== "Message") {
      throw new Error(data?.deleteMessage.message ?? "Failed to delete message")
    }
  }

  function handleUpdateRollCall(rollCall: RollCallFieldsFragment) {
    if (chatId.value === null || rollCall.chatId !== chatId.value) {
      return
    }

    revision++
    messages.value = messages.value.map((item) =>
      item.__typename === "Message" && item.id === rollCall.messageId
        ? { ...item, rollCall }
        : item,
    )
  }

  async function markRollCall(rollCallId: number) {
    const { data } = await apolloClient.mutate({
      mutation: MarkRollCallDocument,
      variables: { rollCallId },
    })

    const result = data?.markRollCall
    if (result?.__typename !== "RollCall") {
      throw new Error(result?.message ?? "Failed to mark roll call")
    }

    handleUpdateRollCall(result)
  }

  async function unmarkRollCall(rollCallId: number) {
    const { data } = await apolloClient.mutate({
      mutation: UnmarkRollCallDocument,
      variables: { rollCallId },
    })

    const result = data?.unmarkRollCall
    if (result?.__typename !== "RollCall") {
      throw new Error(result?.message ?? "Failed to unmark roll call")
    }

    handleUpdateRollCall(result)
  }

  function prepend(item: HistoryItem) {
    if (messages.value.some((existing) => existing.id === item.id)) return false
    revision++
    messages.value = [item, ...messages.value]
    totalCount.value++
    return true
  }

  function handleCreateMessage(message: MessageItem & { chat: { id: number } }) {
    if (message.chat.id === chatId.value && !deletedIds.has(message.id)) {
      prepend({ ...message, __typename: "Message" })
    }
  }

  async function handleServiceMessage(event: ServiceFieldsFragment) {
    if (event.chatId !== chatId.value || !prepend(event)) return
    if (event.kind === EServiceKind.Pin || event.kind === EServiceKind.Unpin) {
      await fetchPins()
    } else if (event.kind === EServiceKind.AccountDeleted) {
      // Deleting an account also deletes its messages and pins by cascade.
      await resync()
    }
  }

  function handleUpdateMessage(message: MessageItem & { chat: { id: number } }) {
    if (message.chat.id !== chatId.value) return
    revision++
    previewRevision++
    messages.value = messages.value.map((item) =>
      item.__typename === "Message" && item.id === message.id ? { ...item, ...message } : item,
    )
    pins.value = pins.value.map((item) =>
      item.id === message.id ? { ...item, text: message.text } : item,
    )
  }

  function handleDeleteMessage(message: { id: number; chat: { id: number } }) {
    if (message.chat.id !== chatId.value || deletedIds.has(message.id)) return
    deletedIds.add(message.id)
    previewRevision++
    revision++
    pins.value = pins.value
      .filter((item) => item.id !== message.id)
      .map((item) => (item.replyTo?.id === message.id ? { ...item, replyTo: null } : item))
    const previous = messages.value.length
    messages.value = messages.value
      .filter((item) => item.id !== message.id)
      .map((item) => {
        if (item.__typename === "ChatServiceMessage") {
          return item.messageId === message.id ? { ...item, messageId: null } : item
        }
        return item.replyTo?.id === message.id ? { ...item, replyTo: null } : item
      })
    if (messages.value.length !== previous || totalCount.value > previous) {
      totalCount.value = Math.max(0, totalCount.value - 1)
    }
  }

  return {
    chatId,
    messages,
    pins,
    setPinned,
    handleServiceMessage,
    resync,
    totalCount,
    openChat,
    fetchMessages,
    fetchMessagePosition,
    uploadAttachment,
    sendMessage,
    updateMessage,
    deleteMessage,
    markRollCall,
    unmarkRollCall,
    handleCreateMessage,
    handleUpdateMessage,
    handleDeleteMessage,
    handleUpdateRollCall,
  }
})
