/** Internal type. DO NOT USE DIRECTLY. */
type Exact<T extends { [key: string]: unknown }> = { [K in keyof T]: T[K] }
/** Internal type. DO NOT USE DIRECTLY. */
export type Incremental<T> =
  T | { [P in keyof T]?: P extends " $fragmentName" | "__typename" ? T[P] : never }
import * as Types from "../../base-types"

import gql from "graphql-tag"
import { QueueFieldsFragmentDoc } from "../../queries/queues/queues.generated"
import { UserFieldsFragmentDoc } from "../../fragments/auth.generated"
import * as VueApolloComposable from "@vue/apollo-composable"
import * as VueCompositionApi from "vue"
export type ReactiveFunction<TParam> = () => TParam
export type EUserRole = "STUDENT" | "TEACHER"

export type DeleteQueueMutationVariables = Exact<{
  queueId: number
}>

export type DeleteQueueMutation = {
  deleteQueue:
    | { __typename: "InvalidInputError"; message: string }
    | { __typename: "ObjectAlreadyExistsError"; message: string }
    | { __typename: "ObjectNotFoundError"; message: string }
    | {
        __typename: "Queue"
        id: number
        universityGroupId: number
        title: string
        members: Array<{
          id: number
          position: number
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

export const DeleteQueueDocument = gql`
  mutation DeleteQueue($queueId: Int!) {
    deleteQueue(queueId: $queueId) {
      __typename
      ... on Queue {
        ...QueueFields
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
  ${QueueFieldsFragmentDoc}
`

/**
 * __useDeleteQueueMutation__
 *
 * To run a mutation, you first call `useDeleteQueueMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useDeleteQueueMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useDeleteQueueMutation({
 *   variables: {
 *     queueId: // value for 'queueId'
 *   },
 * });
 */
export function useDeleteQueueMutation(
  options:
    | VueApolloComposable.UseMutationOptions<DeleteQueueMutation, DeleteQueueMutationVariables>
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<DeleteQueueMutation, DeleteQueueMutationVariables>
      > = {},
) {
  return VueApolloComposable.useMutation<DeleteQueueMutation, DeleteQueueMutationVariables>(
    DeleteQueueDocument,
    options,
  )
}
export type DeleteQueueMutationCompositionFunctionResult = VueApolloComposable.UseMutationReturn<
  DeleteQueueMutation,
  DeleteQueueMutationVariables
>
