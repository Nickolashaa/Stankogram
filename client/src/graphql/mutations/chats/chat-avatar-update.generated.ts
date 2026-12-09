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

export type ChatAvatarUpdateMutationVariables = Exact<{
  chatId: number
  file: File
}>

export type ChatAvatarUpdateMutation = {
  chatAvatarUpdate:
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

export const ChatAvatarUpdateDocument = gql`
  mutation ChatAvatarUpdate($chatId: Int!, $file: Upload!) {
    chatAvatarUpdate(chatId: $chatId, file: $file) {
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
 * __useChatAvatarUpdateMutation__
 *
 * To run a mutation, you first call `useChatAvatarUpdateMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useChatAvatarUpdateMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useChatAvatarUpdateMutation({
 *   variables: {
 *     chatId: // value for 'chatId'
 *     file: // value for 'file'
 *   },
 * });
 */
export function useChatAvatarUpdateMutation(
  options:
    | VueApolloComposable.UseMutationOptions<
        ChatAvatarUpdateMutation,
        ChatAvatarUpdateMutationVariables
      >
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<
          ChatAvatarUpdateMutation,
          ChatAvatarUpdateMutationVariables
        >
      > = {},
) {
  return VueApolloComposable.useMutation<
    ChatAvatarUpdateMutation,
    ChatAvatarUpdateMutationVariables
  >(ChatAvatarUpdateDocument, options)
}
export type ChatAvatarUpdateMutationCompositionFunctionResult =
  VueApolloComposable.UseMutationReturn<ChatAvatarUpdateMutation, ChatAvatarUpdateMutationVariables>
