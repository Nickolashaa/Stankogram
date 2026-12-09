/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] }
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends " $fragmentName" | "__typename" ? T[P] : never }
import * as Types from "../../base-types"

import gql from "graphql-tag"
import { ChatFieldsFragmentDoc } from "../../fragments/chats.generated"
import * as VueApolloComposable from "@vue/apollo-composable"
import * as VueCompositionApi from "vue"
export type ReactiveFunction<TParam> = () => TParam
export type EChatType = "PRIVATE" | "PUBLIC" | "UNIVERSITY"

export type ChatAvatarDeleteMutationVariables = Exact<{
  chatId: number
}>

export type ChatAvatarDeleteMutation = {
  chatAvatarDelete:
    | {
        __typename: "Chat"
        id: number
        createdAt: string
        type: Types.EChatType
        title: string
        avatarUrl: string | null
        universityGroup: { id: number; title: string } | null
      }
    | { __typename: "InvalidInputError"; message: string }
    | { __typename: "ObjectNotFoundError"; message: string }
}

export const ChatAvatarDeleteDocument = gql`
  mutation ChatAvatarDelete($chatId: Int!) {
    chatAvatarDelete(chatId: $chatId) {
      __typename
      ... on Chat {
        ...ChatFields
      }
      ... on InvalidInputError {
        message
      }
      ... on ObjectNotFoundError {
        message
      }
    }
  }
  ${ChatFieldsFragmentDoc}
`

/**
 * __useChatAvatarDeleteMutation__
 *
 * To run a mutation, you first call `useChatAvatarDeleteMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useChatAvatarDeleteMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useChatAvatarDeleteMutation({
 *   variables: {
 *     chatId: // value for 'chatId'
 *   },
 * });
 */
export function useChatAvatarDeleteMutation(
  options:
    | VueApolloComposable.UseMutationOptions<
        ChatAvatarDeleteMutation,
        ChatAvatarDeleteMutationVariables
      >
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<
          ChatAvatarDeleteMutation,
          ChatAvatarDeleteMutationVariables
        >
      > = {},
) {
  return VueApolloComposable.useMutation<
    ChatAvatarDeleteMutation,
    ChatAvatarDeleteMutationVariables
  >(ChatAvatarDeleteDocument, options)
}
export type ChatAvatarDeleteMutationCompositionFunctionResult =
  VueApolloComposable.UseMutationReturn<ChatAvatarDeleteMutation, ChatAvatarDeleteMutationVariables>
