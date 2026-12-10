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

export type RollCallFieldsFragment = {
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

export type MarkRollCallMutationVariables = Exact<{
  rollCallId: number
}>

export type MarkRollCallMutation = {
  markRollCall:
    | { __typename: "InvalidInputError"; message: string }
    | { __typename: "ObjectAlreadyExistsError"; message: string }
    | { __typename: "ObjectNotFoundError"; message: string }
    | {
        __typename: "RollCall"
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

export const RollCallFieldsFragmentDoc = gql`
  fragment RollCallFields on RollCall {
    id
    messageId
    chatId
    deadline
    marks {
      id
      createdAt
      user {
        ...UserFields
      }
    }
  }
  ${UserFieldsFragmentDoc}
`
export const MarkRollCallDocument = gql`
  mutation MarkRollCall($rollCallId: Int!) {
    markRollCall(rollCallId: $rollCallId) {
      __typename
      ... on RollCall {
        ...RollCallFields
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
  ${RollCallFieldsFragmentDoc}
`

/**
 * __useMarkRollCallMutation__
 *
 * To run a mutation, you first call `useMarkRollCallMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useMarkRollCallMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useMarkRollCallMutation({
 *   variables: {
 *     rollCallId: // value for 'rollCallId'
 *   },
 * });
 */
export function useMarkRollCallMutation(
  options:
    | VueApolloComposable.UseMutationOptions<MarkRollCallMutation, MarkRollCallMutationVariables>
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<MarkRollCallMutation, MarkRollCallMutationVariables>
      > = {},
) {
  return VueApolloComposable.useMutation<MarkRollCallMutation, MarkRollCallMutationVariables>(
    MarkRollCallDocument,
    options,
  )
}
export type MarkRollCallMutationCompositionFunctionResult = VueApolloComposable.UseMutationReturn<
  MarkRollCallMutation,
  MarkRollCallMutationVariables
>
