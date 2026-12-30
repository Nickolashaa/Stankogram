import type { HistoryItem, MessageItem, PinnedMessage } from "@/stores/messages"
import type { ServiceFieldsFragment } from "@/graphql/fragments/messages.generated"
import { formatDaySeparator, isSameDay, plural } from "./format"
import { messagePreview } from "./media"

export type HistoryRow =
  | { kind: "message"; key: string; message: MessageItem; showTime: boolean; edited: boolean }
  | { kind: "service"; key: string; events: ServiceFieldsFragment[] }
  | { kind: "day"; key: string; label: string }

function minuteOf(timestamp: string) {
  return Math.floor(Date.parse(timestamp) / 60000)
}

// The chat uses column-reverse. The input and rows are newest first.
export function historyRows(items: HistoryItem[]) {
  const rows: HistoryRow[] = []
  items.forEach((item, index) => {
    const row = rows.at(-1)
    if (item.__typename === "Message") {
      rows.push({
        kind: "message",
        key: `message-${item.id}`,
        message: item,
        showTime:
          row?.kind !== "message" || minuteOf(row.message.createdAt) !== minuteOf(item.createdAt),
        edited: item.updatedAt !== item.createdAt,
      })
    } else {
      const previous = row?.kind === "service" ? row.events[0] : null
      if (
        row?.kind === "service" &&
        previous &&
        ((item.queueId !== null && item.queueId === previous.queueId) ||
          (item.rollCallId !== null && item.rollCallId === previous.rollCallId))
      ) {
        row.events.push(item)
        row.key = `service-${item.id}`
      } else {
        rows.push({ kind: "service", key: `service-${item.id}`, events: [item] })
      }
    }
    const older = items[index + 1]
    if (!older || !isSameDay(item.createdAt, older.createdAt)) {
      const label = formatDaySeparator(item.createdAt)
      rows.push({ kind: "day", key: `day-${label}`, label })
    }
  })
  return rows
}

export function pinnedPreview(item: PinnedMessage) {
  const prefix = item.rollCall ? "Перекличка · " : item.replyTo ? "Ответ · " : ""
  return prefix + messagePreview(item)
}

export function serviceText(event: ServiceFieldsFragment) {
  const { actor, target, title, previousTitle, amount, fromPosition, toPosition } = event
  switch (event.kind) {
    case "PIN":
      return `${actor} закрепляет сообщение`
    case "UNPIN":
      return `${actor} открепляет сообщение`
    case "CHAT_CREATED":
      return `${actor} создаёт беседу «${title}»`
    case "CHAT_RENAMED":
      return `${actor} меняет название беседы с «${previousTitle}» на «${title}»`
    case "AVATAR_CHANGED":
      return `${actor} меняет фотографию беседы`
    case "AVATAR_DELETED":
      return `${actor} удаляет фотографию беседы`
    case "MEMBER_ADDED":
      return `${actor} добавляет в беседу · ${target}`
    case "MEMBER_REMOVED":
      return `${actor} исключает из беседы · ${target}`
    case "MEMBER_LEFT":
      return `${actor} покидает беседу`
    case "ADMIN_GRANTED":
      return `${actor} назначает администратора · ${target}`
    case "ADMIN_REVOKED":
      return `${actor} снимает права администратора · ${target}`
    case "ADMIN_TRANSFERRED":
      return `Права администратора автоматически получает ${target}`
    case "HEAD_GRANTED":
      return `${actor} назначает старосту · ${target}`
    case "HEAD_REVOKED":
      return `${actor} снимает права старосты · ${target}`
    case "MUTED":
      return `${actor} запрещает отправку сообщений · ${target}`
    case "UNMUTED":
      return `${actor} разрешает отправку сообщений · ${target}`
    case "GROUP_RENAMED":
      return `${actor} меняет название группы с «${previousTitle}» на «${title}»`
    case "STUDENT_ADDED":
      return `${actor} добавляет в учебную группу · ${target}`
    case "STUDENT_REMOVED":
      return `${actor} исключает из учебной группы · ${target}`
    case "MEMBERS_IMPORTED":
      return `${actor} добавляет в беседу ${amount} ${plural(amount ?? 0, ["участника", "участников", "участников"])} при импорте`
    case "ACCOUNT_DELETED":
      return `${actor} удаляет аккаунт · ${target}`
    case "QUEUE_CREATED":
      return `${actor} создаёт очередь «${title}»`
    case "QUEUE_RENAMED":
      return `${actor} переименовывает очередь «${previousTitle}» в «${title}»`
    case "QUEUE_DELETED":
      return `${actor} удаляет очередь «${title}»`
    case "QUEUE_JOINED":
      return `${actor} вступает в очередь «${title}»`
    case "QUEUE_LEFT":
      return target
        ? `${target} покидает очередь «${title}» · ${actor}`
        : `${actor} покидает очередь «${title}»`
    case "QUEUE_MOVED":
      return `${actor} меняет позицию в очереди «${title}» · ${target} · ${fromPosition} → ${toPosition}`
    case "ROLL_CALL_MARKED":
      return `${actor} отмечается на перекличке`
    case "ROLL_CALL_UNMARKED":
      return `${actor} снимает отметку на перекличке`
  }
}
