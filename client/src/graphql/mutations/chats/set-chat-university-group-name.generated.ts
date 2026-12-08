/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] }
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends " $fragmentName" | "__typename" ? T[P] : never }
import * as Types from "../../base-types"

import gql from "graphql-tag"
import * as VueApolloComposable from "@vue/apollo-composable"
import * as VueCompositionApi from "vue"
export type ReactiveFunction<TParam> = () => TParam
export type SetChatUniversityGroupNameMutationVariables = Exact<{
  chatId: number
  universityGroupName: string
}>

export type SetChatUniversityGroupNameMutation = {
  setChatUniversityGroupName:
    | { __typename: "Chat"; id: number; universityGroupName: string | null }
    | { __typename: "InvalidInputError"; message: string }
    | { __typename: "ObjectAlreadyExistsError"; message: string }
    | { __typename: "ObjectNotFoundError"; message: string }
}

export const SetChatUniversityGroupNameDocument = gql`
  mutation SetChatUniversityGroupName($chatId: Int!, $universityGroupName: String!) {
    setChatUniversityGroupName(chatId: $chatId, universityGroupName: $universityGroupName) {
      __typename
      ... on Chat {
        id
        universityGroupName
      }
      ... on InvalidInputError {
        message
      }
      ... on ObjectNotFoundError {
        message
      }
      ... on ObjectAlreadyExistsError {
        message
      }
    }
  }
`

/**
 * __useSetChatUniversityGroupNameMutation__
 *
 * To run a mutation, you first call `useSetChatUniversityGroupNameMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useSetChatUniversityGroupNameMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useSetChatUniversityGroupNameMutation({
 *   variables: {
 *     chatId: // value for 'chatId'
 *     universityGroupName: // value for 'universityGroupName'
 *   },
 * });
 */
export function useSetChatUniversityGroupNameMutation(
  options:
    | VueApolloComposable.UseMutationOptions<
        SetChatUniversityGroupNameMutation,
        SetChatUniversityGroupNameMutationVariables
      >
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<
          SetChatUniversityGroupNameMutation,
          SetChatUniversityGroupNameMutationVariables
        >
      > = {},
) {
  return VueApolloComposable.useMutation<
    SetChatUniversityGroupNameMutation,
    SetChatUniversityGroupNameMutationVariables
  >(SetChatUniversityGroupNameDocument, options)
}
export type SetChatUniversityGroupNameMutationCompositionFunctionResult =
  VueApolloComposable.UseMutationReturn<
    SetChatUniversityGroupNameMutation,
    SetChatUniversityGroupNameMutationVariables
  >
