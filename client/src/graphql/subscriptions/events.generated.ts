/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] }
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends " $fragmentName" | "__typename" ? T[P] : never }
import * as Types from "../base-types"

import gql from "graphql-tag"
import {
  AttachmentFieldsFragmentDoc,
  MessageFieldsFragmentDoc,
  ServiceFieldsFragmentDoc,
} from "../fragments/messages.generated"
import { UserFieldsFragmentDoc } from "../fragments/auth.generated"
import { RollCallFieldsFragmentDoc } from "../mutations/roll-calls/mark-roll-call.generated"
import { QueueFieldsFragmentDoc } from "../queries/queues/queues.generated"
import * as VueApolloComposable from "@vue/apollo-composable"
import * as VueCompositionApi from "vue"
export type ReactiveFunction<TParam> = () => TParam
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

export type EUserRole = "STUDENT" | "TEACHER"

export type EventsSubscriptionVariables = Exact<{ [key: string]: never }>

export type EventsSubscription = {
  events:
    | {
        __typename: "AddChatParticipant"
        chatId: number
        participant: {
          id: number
          isAdmin: boolean
          isMuted: boolean
          lastReadAt: string | null
          user: {
            id: number
            createdAt: string
            updatedAt: string
            name: string
            surname: string
            patronymic: string | null
            email: string
            role: Types.EUserRole
            isAdmin: boolean
            isBlocked: boolean
            isOnline: boolean
            lastOnlineAt: string | null
            avatarUrl: string
            universityGroup: { id: number; title: string } | null
          }
        }
      }
    | {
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
    | {
        __typename: "CreateMessage"
        message: {
          id: number
          createdAt: string
          updatedAt: string
          pinnedAt: string | null
          text: string
          user: {
            id: number
            createdAt: string
            updatedAt: string
            name: string
            surname: string
            patronymic: string | null
            email: string
            role: Types.EUserRole
            isAdmin: boolean
            isBlocked: boolean
            isOnline: boolean
            lastOnlineAt: string | null
            avatarUrl: string
            universityGroup: { id: number; title: string } | null
          }
          rollCall: {
            id: number
            messageId: number
            chatId: number
            deadline: string
            marks: Array<{
              id: number
              createdAt: string
              user: {
                id: number
                createdAt: string
                updatedAt: string
                name: string
                surname: string
                patronymic: string | null
                email: string
                role: Types.EUserRole
                isAdmin: boolean
                isBlocked: boolean
                isOnline: boolean
                lastOnlineAt: string | null
                avatarUrl: string
                universityGroup: { id: number; title: string } | null
              }
            }>
          } | null
          chat: { id: number }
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
          replyTo: {
            id: number
            text: string
            user: { id: number; name: string; surname: string }
          } | null
        }
      }
    | {
        __typename: "CreateQueue"
        queue: {
          id: number
          universityGroupId: number
          title: string
          members: Array<{
            id: number
            position: number
            user: {
              id: number
              createdAt: string
              updatedAt: string
              name: string
              surname: string
              patronymic: string | null
              email: string
              role: Types.EUserRole
              isAdmin: boolean
              isBlocked: boolean
              isOnline: boolean
              lastOnlineAt: string | null
              avatarUrl: string
              universityGroup: { id: number; title: string } | null
            }
          }>
        }
      }
    | { __typename: "DeleteMessage"; message: { id: number; chat: { id: number } } }
    | { __typename: "DeleteQueue"; queue: { id: number; universityGroupId: number } }
    | { __typename: "RemoveChatParticipant"; chatId: number; userId: number }
    | {
        __typename: "UpdateMessage"
        message: {
          id: number
          createdAt: string
          updatedAt: string
          pinnedAt: string | null
          text: string
          user: {
            id: number
            createdAt: string
            updatedAt: string
            name: string
            surname: string
            patronymic: string | null
            email: string
            role: Types.EUserRole
            isAdmin: boolean
            isBlocked: boolean
            isOnline: boolean
            lastOnlineAt: string | null
            avatarUrl: string
            universityGroup: { id: number; title: string } | null
          }
          chat: { id: number }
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
          replyTo: {
            id: number
            text: string
            user: { id: number; name: string; surname: string }
          } | null
        }
      }
    | {
        __typename: "UpdateQueue"
        queue: {
          id: number
          universityGroupId: number
          title: string
          members: Array<{
            id: number
            position: number
            user: {
              id: number
              createdAt: string
              updatedAt: string
              name: string
              surname: string
              patronymic: string | null
              email: string
              role: Types.EUserRole
              isAdmin: boolean
              isBlocked: boolean
              isOnline: boolean
              lastOnlineAt: string | null
              avatarUrl: string
              universityGroup: { id: number; title: string } | null
            }
          }>
        }
      }
    | {
        __typename: "UpdateRollCall"
        rollCall: {
          id: number
          messageId: number
          chatId: number
          deadline: string
          marks: Array<{
            id: number
            createdAt: string
            user: {
              id: number
              createdAt: string
              updatedAt: string
              name: string
              surname: string
              patronymic: string | null
              email: string
              role: Types.EUserRole
              isAdmin: boolean
              isBlocked: boolean
              isOnline: boolean
              lastOnlineAt: string | null
              avatarUrl: string
              universityGroup: { id: number; title: string } | null
            }
          }>
        }
      }
}

export const EventsDocument = gql`
  subscription Events {
    events(includeServiceMessages: true) {
      ...ServiceFields
      __typename
      ... on CreateMessage {
        message {
          ...MessageFields
          user {
            ...UserFields
          }
          rollCall {
            ...RollCallFields
          }
          chat {
            id
          }
        }
      }
      ... on UpdateMessage {
        message {
          ...MessageFields
          user {
            ...UserFields
          }
          chat {
            id
          }
        }
      }
      ... on DeleteMessage {
        message {
          id
          chat {
            id
          }
        }
      }
      ... on AddChatParticipant {
        chatId
        participant {
          id
          isAdmin
          isMuted
          lastReadAt
          user {
            ...UserFields
          }
        }
      }
      ... on RemoveChatParticipant {
        chatId
        userId
      }
      ... on CreateQueue {
        queue {
          ...QueueFields
        }
      }
      ... on UpdateQueue {
        queue {
          ...QueueFields
        }
      }
      ... on DeleteQueue {
        queue {
          id
          universityGroupId
        }
      }
      ... on UpdateRollCall {
        rollCall {
          ...RollCallFields
        }
      }
    }
  }
  ${ServiceFieldsFragmentDoc}
  ${MessageFieldsFragmentDoc}
  ${UserFieldsFragmentDoc}
  ${RollCallFieldsFragmentDoc}
  ${QueueFieldsFragmentDoc}
`

/**
 * __useEventsSubscription__
 *
 * To run a query within a Vue component, call `useEventsSubscription` and pass it any options that fit your needs.
 * When your component renders, `useEventsSubscription` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param options that will be passed into the subscription, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/subscription.html#options;
 *
 * @example
 * const { result, loading, error } = useEventsSubscription();
 */
export function useEventsSubscription(
  options:
    | VueApolloComposable.UseSubscriptionOptions<EventsSubscription, EventsSubscriptionVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseSubscriptionOptions<EventsSubscription, EventsSubscriptionVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseSubscriptionOptions<EventsSubscription, EventsSubscriptionVariables>
      > = {},
) {
  return VueApolloComposable.useSubscription<EventsSubscription, EventsSubscriptionVariables>(
    EventsDocument,
    {},
    options,
  )
}
export type EventsSubscriptionCompositionFunctionResult = VueApolloComposable.UseSubscriptionReturn<
  EventsSubscription,
  EventsSubscriptionVariables
>
