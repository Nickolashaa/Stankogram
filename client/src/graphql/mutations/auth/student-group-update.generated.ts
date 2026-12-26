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
export type StudentGroupUpdateMutationVariables = Exact<{
  userId: number
  groupId?: number | null | undefined
}>

export type StudentGroupUpdateMutation = {
  studentGroupUpdate:
    | { __typename: "InvalidInputError"; message: string }
    | { __typename: "ObjectAlreadyExistsError"; message: string }
    | { __typename: "ObjectNotFoundError"; message: string }
    | { __typename: "User"; id: number; universityGroup: { id: number; title: string } | null }
}

export const StudentGroupUpdateDocument = gql`
  mutation StudentGroupUpdate($userId: Int!, $groupId: Int) {
    studentGroupUpdate(userId: $userId, groupId: $groupId) {
      __typename
      ... on User {
        id
        universityGroup {
          id
          title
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
`

/**
 * __useStudentGroupUpdateMutation__
 *
 * To run a mutation, you first call `useStudentGroupUpdateMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useStudentGroupUpdateMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useStudentGroupUpdateMutation({
 *   variables: {
 *     userId: // value for 'userId'
 *     groupId: // value for 'groupId'
 *   },
 * });
 */
export function useStudentGroupUpdateMutation(
  options:
    | VueApolloComposable.UseMutationOptions<
        StudentGroupUpdateMutation,
        StudentGroupUpdateMutationVariables
      >
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<
          StudentGroupUpdateMutation,
          StudentGroupUpdateMutationVariables
        >
      > = {},
) {
  return VueApolloComposable.useMutation<
    StudentGroupUpdateMutation,
    StudentGroupUpdateMutationVariables
  >(StudentGroupUpdateDocument, options)
}
export type StudentGroupUpdateMutationCompositionFunctionResult =
  VueApolloComposable.UseMutationReturn<
    StudentGroupUpdateMutation,
    StudentGroupUpdateMutationVariables
  >
