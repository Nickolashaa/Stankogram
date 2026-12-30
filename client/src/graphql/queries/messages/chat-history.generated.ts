/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] }
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends " $fragmentName" | "__typename" ? T[P] : never }
import * as Types from "../../base-types"

import gql from "graphql-tag"
import {
  AttachmentFieldsFragmentDoc,
  MessageFieldsFragmentDoc,
  ServiceFieldsFragmentDoc,
} from "../../fragments/messages.generated"
import { UserFieldsFragmentDoc } from "../../fragments/auth.generated"
import { RollCallFieldsFragmentDoc } from "../../mutations/roll-calls/mark-roll-call.generated"
import * as VueApolloComposable from "@vue/apollo-composable"
import * as VueCompositionApi from "vue"
export type ReactiveFunction<TParam> = () => TParam
export type BasePaginationIn = {
  limit?: number | null | undefined
  offset?: number | null | undefined
}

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

export type ChatHistoryQueryVariables = Exact<{
  chatId: number
  pagination?: Types.BasePaginationIn | null | undefined
}>

export type ChatHistoryQuery = {
  chatHistory: {
    count: number
    items: Array<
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
          __typename: "Message"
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
    >
  }
}

export const ChatHistoryDocument = gql`
  query ChatHistory($chatId: Int!, $pagination: BasePaginationIn) {
    chatHistory(chatId: $chatId, pagination: $pagination) {
      count
      items {
        __typename
        ...ServiceFields
        ... on Message {
          ...MessageFields
          user {
            ...UserFields
          }
          rollCall {
            ...RollCallFields
          }
        }
      }
    }
  }
  ${ServiceFieldsFragmentDoc}
  ${MessageFieldsFragmentDoc}
  ${UserFieldsFragmentDoc}
  ${RollCallFieldsFragmentDoc}
`

/**
 * __useChatHistoryQuery__
 *
 * To run a query within a Vue component, call `useChatHistoryQuery` and pass it any options that fit your needs.
 * When your component renders, `useChatHistoryQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param variables that will be passed into the query
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useChatHistoryQuery({
 *   chatId: // value for 'chatId'
 *   pagination: // value for 'pagination'
 * });
 */
export function useChatHistoryQuery(
  variables:
    | ChatHistoryQueryVariables
    | VueCompositionApi.Ref<ChatHistoryQueryVariables>
    | ReactiveFunction<ChatHistoryQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<ChatHistoryQuery, ChatHistoryQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<ChatHistoryQuery, ChatHistoryQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<ChatHistoryQuery, ChatHistoryQueryVariables>
      > = {},
) {
  return VueApolloComposable.useQuery<ChatHistoryQuery, ChatHistoryQueryVariables>(
    ChatHistoryDocument,
    variables,
    options,
  )
}
export function useChatHistoryLazyQuery(
  variables?:
    | ChatHistoryQueryVariables
    | VueCompositionApi.Ref<ChatHistoryQueryVariables>
    | ReactiveFunction<ChatHistoryQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<ChatHistoryQuery, ChatHistoryQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<ChatHistoryQuery, ChatHistoryQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<ChatHistoryQuery, ChatHistoryQueryVariables>
      > = {},
) {
  return VueApolloComposable.useLazyQuery<ChatHistoryQuery, ChatHistoryQueryVariables>(
    ChatHistoryDocument,
    variables,
    options,
  )
}
export type ChatHistoryQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  ChatHistoryQuery,
  ChatHistoryQueryVariables
>
