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
export type UpdateUniversityGroupMutationVariables = Exact<{
  id: number
  title: string
}>

export type UpdateUniversityGroupMutation = {
  updateUniversityGroup:
    | { __typename: "ObjectAlreadyExistsError"; message: string }
    | { __typename: "ObjectNotFoundError"; message: string }
    | { __typename: "UniversityGroup"; id: number; title: string }
}

export const UpdateUniversityGroupDocument = gql`
  mutation UpdateUniversityGroup($id: Int!, $title: String!) {
    updateUniversityGroup(id: $id, title: $title) {
      __typename
      ... on UniversityGroup {
        id
        title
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
 * __useUpdateUniversityGroupMutation__
 *
 * To run a mutation, you first call `useUpdateUniversityGroupMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useUpdateUniversityGroupMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useUpdateUniversityGroupMutation({
 *   variables: {
 *     id: // value for 'id'
 *     title: // value for 'title'
 *   },
 * });
 */
export function useUpdateUniversityGroupMutation(
  options:
    | VueApolloComposable.UseMutationOptions<
        UpdateUniversityGroupMutation,
        UpdateUniversityGroupMutationVariables
      >
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<
          UpdateUniversityGroupMutation,
          UpdateUniversityGroupMutationVariables
        >
      > = {},
) {
  return VueApolloComposable.useMutation<
    UpdateUniversityGroupMutation,
    UpdateUniversityGroupMutationVariables
  >(UpdateUniversityGroupDocument, options)
}
export type UpdateUniversityGroupMutationCompositionFunctionResult =
  VueApolloComposable.UseMutationReturn<
    UpdateUniversityGroupMutation,
    UpdateUniversityGroupMutationVariables
  >
