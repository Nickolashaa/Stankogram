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

export type UserAvatarUpdateMutationVariables = Exact<{
  file: File
}>

export type UserAvatarUpdateMutation = {
  userAvatarUpdate:
    | { __typename: "InvalidInputError"; message: string }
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

export const UserAvatarUpdateDocument = gql`
  mutation UserAvatarUpdate($file: Upload!) {
    userAvatarUpdate(file: $file) {
      __typename
      ... on User {
        ...UserFields
      }
      ... on InvalidInputError {
        message
      }
    }
  }
  ${UserFieldsFragmentDoc}
`

/**
 * __useUserAvatarUpdateMutation__
 *
 * To run a mutation, you first call `useUserAvatarUpdateMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useUserAvatarUpdateMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useUserAvatarUpdateMutation({
 *   variables: {
 *     file: // value for 'file'
 *   },
 * });
 */
export function useUserAvatarUpdateMutation(
  options:
    | VueApolloComposable.UseMutationOptions<
        UserAvatarUpdateMutation,
        UserAvatarUpdateMutationVariables
      >
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<
          UserAvatarUpdateMutation,
          UserAvatarUpdateMutationVariables
        >
      > = {},
) {
  return VueApolloComposable.useMutation<
    UserAvatarUpdateMutation,
    UserAvatarUpdateMutationVariables
  >(UserAvatarUpdateDocument, options)
}
export type UserAvatarUpdateMutationCompositionFunctionResult =
  VueApolloComposable.UseMutationReturn<UserAvatarUpdateMutation, UserAvatarUpdateMutationVariables>
