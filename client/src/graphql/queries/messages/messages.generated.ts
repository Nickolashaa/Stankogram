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

export type EUserRole = "STUDENT" | "TEACHER"

export type MessageFiltersIn = {
  chatId: number
  pinnedOnly?: boolean
}

export type MessagesQueryVariables = Exact<{
  filters: Types.MessageFiltersIn
  pagination?: Types.BasePaginationIn | null | undefined
}>

export type MessagesQuery = {
  messages: {
    count: number
    messages: Array<{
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
    }>
  }
}

export type PinnedMessagesQueryVariables = Exact<{
  chatId: number
}>

export type PinnedMessagesQuery = {
  messages: {
    messages: Array<{
      id: number
      pinnedAt: string | null
      createdAt: string
      text: string
      user: { name: string; surname: string }
      attachments: Array<{ kind: Types.EAttachmentKind; name: string }>
      replyTo: { id: number } | null
      rollCall: { id: number } | null
    }>
  }
}

export const MessagesDocument = gql`
  query Messages($filters: MessageFiltersIn!, $pagination: BasePaginationIn) {
    messages(filters: $filters, pagination: $pagination) {
      count
      messages {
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
  ${MessageFieldsFragmentDoc}
  ${UserFieldsFragmentDoc}
  ${RollCallFieldsFragmentDoc}
`

/**
 * __useMessagesQuery__
 *
 * To run a query within a Vue component, call `useMessagesQuery` and pass it any options that fit your needs.
 * When your component renders, `useMessagesQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param variables that will be passed into the query
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useMessagesQuery({
 *   filters: // value for 'filters'
 *   pagination: // value for 'pagination'
 * });
 */
export function useMessagesQuery(
  variables:
    | MessagesQueryVariables
    | VueCompositionApi.Ref<MessagesQueryVariables>
    | ReactiveFunction<MessagesQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<MessagesQuery, MessagesQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<MessagesQuery, MessagesQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<MessagesQuery, MessagesQueryVariables>
      > = {},
) {
  return VueApolloComposable.useQuery<MessagesQuery, MessagesQueryVariables>(
    MessagesDocument,
    variables,
    options,
  )
}
export function useMessagesLazyQuery(
  variables?:
    | MessagesQueryVariables
    | VueCompositionApi.Ref<MessagesQueryVariables>
    | ReactiveFunction<MessagesQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<MessagesQuery, MessagesQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<MessagesQuery, MessagesQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<MessagesQuery, MessagesQueryVariables>
      > = {},
) {
  return VueApolloComposable.useLazyQuery<MessagesQuery, MessagesQueryVariables>(
    MessagesDocument,
    variables,
    options,
  )
}
export type MessagesQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  MessagesQuery,
  MessagesQueryVariables
>
export const PinnedMessagesDocument = gql`
  query PinnedMessages($chatId: Int!) {
    messages(
      filters: { chatId: $chatId, pinnedOnly: true }
      pagination: { limit: null, offset: 0 }
    ) {
      messages {
        id
        pinnedAt
        createdAt
        text
        user {
          name
          surname
        }
        attachments {
          kind
          name
        }
        replyTo {
          id
        }
        rollCall {
          id
        }
      }
    }
  }
`

/**
 * __usePinnedMessagesQuery__
 *
 * To run a query within a Vue component, call `usePinnedMessagesQuery` and pass it any options that fit your needs.
 * When your component renders, `usePinnedMessagesQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param variables that will be passed into the query
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = usePinnedMessagesQuery({
 *   chatId: // value for 'chatId'
 * });
 */
export function usePinnedMessagesQuery(
  variables:
    | PinnedMessagesQueryVariables
    | VueCompositionApi.Ref<PinnedMessagesQueryVariables>
    | ReactiveFunction<PinnedMessagesQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<PinnedMessagesQuery, PinnedMessagesQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<PinnedMessagesQuery, PinnedMessagesQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<PinnedMessagesQuery, PinnedMessagesQueryVariables>
      > = {},
) {
  return VueApolloComposable.useQuery<PinnedMessagesQuery, PinnedMessagesQueryVariables>(
    PinnedMessagesDocument,
    variables,
    options,
  )
}
export function usePinnedMessagesLazyQuery(
  variables?:
    | PinnedMessagesQueryVariables
    | VueCompositionApi.Ref<PinnedMessagesQueryVariables>
    | ReactiveFunction<PinnedMessagesQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<PinnedMessagesQuery, PinnedMessagesQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<PinnedMessagesQuery, PinnedMessagesQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<PinnedMessagesQuery, PinnedMessagesQueryVariables>
      > = {},
) {
  return VueApolloComposable.useLazyQuery<PinnedMessagesQuery, PinnedMessagesQueryVariables>(
    PinnedMessagesDocument,
    variables,
    options,
  )
}
export type PinnedMessagesQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  PinnedMessagesQuery,
  PinnedMessagesQueryVariables
>
