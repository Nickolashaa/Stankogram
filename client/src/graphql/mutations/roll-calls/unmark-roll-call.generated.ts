/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] }
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends " $fragmentName" | "__typename" ? T[P] : never }
import * as Types from "../../base-types"

import gql from "graphql-tag"
import { RollCallFieldsFragmentDoc } from "./mark-roll-call.generated"
import { UserFieldsFragmentDoc } from "../../fragments/auth.generated"
import * as VueApolloComposable from "@vue/apollo-composable"
import * as VueCompositionApi from "vue"
export type ReactiveFunction<TParam> = () => TParam
export type EUserRole = "STUDENT" | "TEACHER"

export type UnmarkRollCallMutationVariables = Exact<{
  rollCallId: number
}>

export type UnmarkRollCallMutation = {
  unmarkRollCall:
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

export const UnmarkRollCallDocument = gql`
  mutation UnmarkRollCall($rollCallId: Int!) {
    unmarkRollCall(rollCallId: $rollCallId) {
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
 * __useUnmarkRollCallMutation__
 *
 * To run a mutation, you first call `useUnmarkRollCallMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useUnmarkRollCallMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useUnmarkRollCallMutation({
 *   variables: {
 *     rollCallId: // value for 'rollCallId'
 *   },
 * });
 */
export function useUnmarkRollCallMutation(
  options:
    | VueApolloComposable.UseMutationOptions<
        UnmarkRollCallMutation,
        UnmarkRollCallMutationVariables
      >
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<
          UnmarkRollCallMutation,
          UnmarkRollCallMutationVariables
        >
      > = {},
) {
  return VueApolloComposable.useMutation<UnmarkRollCallMutation, UnmarkRollCallMutationVariables>(
    UnmarkRollCallDocument,
    options,
  )
}
export type UnmarkRollCallMutationCompositionFunctionResult = VueApolloComposable.UseMutationReturn<
  UnmarkRollCallMutation,
  UnmarkRollCallMutationVariables
>
