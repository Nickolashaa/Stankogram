/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] }
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends " $fragmentName" | "__typename" ? T[P] : never }
import * as Types from "../../base-types"

import gql from "graphql-tag"
import { UserFieldsFragmentDoc } from "../../fragments/auth.generated"
import * as VueApolloComposable from "@vue/apollo-composable"
import * as VueCompositionApi from "vue"
export type ReactiveFunction<TParam> = () => TParam
export type EUserRole = "STUDENT" | "TEACHER"

export type UserBlockMutationVariables = Exact<{
  id: number
}>

export type UserBlockMutation = {
  userBlock:
    | { __typename: "InvalidInputError"; message: string }
    | { __typename: "ObjectNotFoundError"; message: string }
    | {
        __typename: "User"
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

export const UserBlockDocument = gql`
  mutation UserBlock($id: Int!) {
    userBlock(id: $id) {
      __typename
      ... on User {
        ...UserFields
      }
      ... on ObjectNotFoundError {
        message
      }
      ... on InvalidInputError {
        message
      }
    }
  }
  ${UserFieldsFragmentDoc}
`

/**
 * __useUserBlockMutation__
 *
 * To run a mutation, you first call `useUserBlockMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useUserBlockMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useUserBlockMutation({
 *   variables: {
 *     id: // value for 'id'
 *   },
 * });
 */
export function useUserBlockMutation(
  options:
    | VueApolloComposable.UseMutationOptions<UserBlockMutation, UserBlockMutationVariables>
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<UserBlockMutation, UserBlockMutationVariables>
      > = {},
) {
  return VueApolloComposable.useMutation<UserBlockMutation, UserBlockMutationVariables>(
    UserBlockDocument,
    options,
  )
}
export type UserBlockMutationCompositionFunctionResult = VueApolloComposable.UseMutationReturn<
  UserBlockMutation,
  UserBlockMutationVariables
>
