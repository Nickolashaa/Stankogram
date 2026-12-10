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

export type CreateQueueMutationVariables = Exact<{
  universityGroupId: number
  title: string
}>

export type CreateQueueMutation = {
  createQueue:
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

export const CreateQueueDocument = gql`
  mutation CreateQueue($universityGroupId: Int!, $title: String!) {
    createQueue(universityGroupId: $universityGroupId, title: $title) {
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
 * __useCreateQueueMutation__
 *
 * To run a mutation, you first call `useCreateQueueMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useCreateQueueMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useCreateQueueMutation({
 *   variables: {
 *     universityGroupId: // value for 'universityGroupId'
 *     title: // value for 'title'
 *   },
 * });
 */
export function useCreateQueueMutation(
  options:
    | VueApolloComposable.UseMutationOptions<CreateQueueMutation, CreateQueueMutationVariables>
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<CreateQueueMutation, CreateQueueMutationVariables>
      > = {},
) {
  return VueApolloComposable.useMutation<CreateQueueMutation, CreateQueueMutationVariables>(
    CreateQueueDocument,
    options,
  )
}
export type CreateQueueMutationCompositionFunctionResult = VueApolloComposable.UseMutationReturn<
  CreateQueueMutation,
  CreateQueueMutationVariables
>
