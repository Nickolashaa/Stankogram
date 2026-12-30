/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends " $fragmentName" | "__typename" ? T[P] : never }
import * as Types from "../base-types"

import gql from "graphql-tag"
export type EAttachmentKind = "FILE" | "IMAGE" | "VIDEO"

export type EServiceKind =
  | "ACCOUNT_DELETED"
  | "ADMIN_GRANTED"
  | "ADMIN_REVOKED"
  | "ADMIN_TRANSFERRED"
  | "AVATAR_CHANGED"
  | "AVATAR_DELETED"
  | "CHAT_CREATED"
  | "CHAT_RENAMED"
  | "GROUP_RENAMED"
  | "HEAD_GRANTED"
  | "HEAD_REVOKED"
  | "MEMBERS_IMPORTED"
  | "MEMBER_ADDED"
  | "MEMBER_LEFT"
  | "MEMBER_REMOVED"
  | "MUTED"
  | "PIN"
  | "QUEUE_CREATED"
  | "QUEUE_DELETED"
  | "QUEUE_JOINED"
  | "QUEUE_LEFT"
  | "QUEUE_MOVED"
  | "QUEUE_RENAMED"
  | "ROLL_CALL_MARKED"
  | "ROLL_CALL_UNMARKED"
  | "STUDENT_ADDED"
  | "STUDENT_REMOVED"
  | "UNMUTED"
  | "UNPIN"

export type AttachmentFieldsFragment = {
  id: number
  kind: Types.EAttachmentKind
  name: string
  contentType: string
  size: number
  width: number | null
  height: number | null
  durationMs: number | null
  url: string
  thumbnailUrl: string | null
  downloadUrl: string
}

export type MessageFieldsFragment = {
  id: number
  createdAt: string
  updatedAt: string
  pinnedAt: string | null
  text: string
  attachments: Array<{
    id: number
    kind: Types.EAttachmentKind
    name: string
    contentType: string
    size: number
    width: number | null
    height: number | null
    durationMs: number | null
    url: string
    thumbnailUrl: string | null
    downloadUrl: string
  }>
  replyTo: { id: number; text: string; user: { id: number; name: string; surname: string } } | null
}

export type ServiceFieldsFragment = {
  __typename: "ChatServiceMessage"
  id: number
  chatId: number
  createdAt: string
  kind: Types.EServiceKind
  actor: string
  target: string | null
  targetId: number | null
  title: string | null
  previousTitle: string | null
  amount: number | null
  fromPosition: number | null
  toPosition: number | null
  messageId: number | null
  queueId: number | null
  rollCallId: number | null
}

export const AttachmentFieldsFragmentDoc = gql`
  fragment AttachmentFields on Attachment {
    id
    kind
    name
    contentType
    size
    width
    height
    durationMs
    url
    thumbnailUrl
    downloadUrl
  }
`
export const MessageFieldsFragmentDoc = gql`
  fragment MessageFields on Message {
    id
    createdAt
    updatedAt
    pinnedAt
    text
    attachments {
      ...AttachmentFields
    }
    replyTo {
      id
      text
      user {
        id
        name
        surname
      }
    }
  }
  ${AttachmentFieldsFragmentDoc}
`
export const ServiceFieldsFragmentDoc = gql`
  fragment ServiceFields on ChatServiceMessage {
    __typename
    id
    chatId
    createdAt
    kind
    actor
    target
    targetId
    title
    previousTitle
    amount
    fromPosition
    toPosition
    messageId
    queueId
    rollCallId
  }
`
