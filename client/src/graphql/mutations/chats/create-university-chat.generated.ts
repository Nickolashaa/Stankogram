/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] }
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends " $fragmentName" | "__typename" ? T[P] : never }
import * as Types from "../../base-types"

import gql from "graphql-tag"
import { ChatFieldsFragmentDoc } from "../../fragments/chats.generated"
import { UserFieldsFragmentDoc } from "../../fragments/auth.generated"
import * as VueApolloComposable from "@vue/apollo-composable"
import * as VueCompositionApi from "vue"
export type ReactiveFunction<TParam> = () => TParam
export type EChatType = "PRIVATE" | "PUBLIC" | "UNIVERSITY"

export type EUserRole = "STUDENT" | "TEACHER"

export type UniversityChatIn = {
  title: string
  universityGroupTitle: string
}

export type CreateUniversityChatMutationVariables = Exact<{
  input: Types.UniversityChatIn
}>

export type CreateUniversityChatMutation = {
  createUniversityChat:
    | {
        __typename: "Chat"
        id: number
        createdAt: string
        type: Types.EChatType
        title: string
        avatarUrl: string | null
        participants: Array<{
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
        }>
        universityGroup: { id: number; title: string } | null
      }
    | { __typename: "InvalidInputError"; message: string }
    | { __typename: "ObjectAlreadyExistsError"; message: string }
    | { __typename: "ObjectNotFoundError"; message: string }
}

export const CreateUniversityChatDocument = gql`
  mutation CreateUniversityChat($input: UniversityChatIn!) {
    createUniversityChat(input: $input) {
      __typename
      ... on Chat {
        ...ChatFields
        participants {
          id
          isAdmin
          isMuted
          lastReadAt
          user {
            ...UserFields
          }
        }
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
  ${ChatFieldsFragmentDoc}
  ${UserFieldsFragmentDoc}
`

/**
 * __useCreateUniversityChatMutation__
 *
 * To run a mutation, you first call `useCreateUniversityChatMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useCreateUniversityChatMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useCreateUniversityChatMutation({
 *   variables: {
 *     input: // value for 'input'
 *   },
 * });
 */
export function useCreateUniversityChatMutation(
  options:
    | VueApolloComposable.UseMutationOptions<
        CreateUniversityChatMutation,
        CreateUniversityChatMutationVariables
      >
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<
          CreateUniversityChatMutation,
          CreateUniversityChatMutationVariables
        >
      > = {},
) {
  return VueApolloComposable.useMutation<
    CreateUniversityChatMutation,
    CreateUniversityChatMutationVariables
  >(CreateUniversityChatDocument, options)
}
export type CreateUniversityChatMutationCompositionFunctionResult =
  VueApolloComposable.UseMutationReturn<
    CreateUniversityChatMutation,
    CreateUniversityChatMutationVariables
  >
