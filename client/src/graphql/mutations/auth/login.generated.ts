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
export type UserCredentialsIn = {
  email: string
  password: string
}

export type LoginMutationVariables = Exact<{
  input: Types.UserCredentialsIn
}>

export type LoginMutation = {
  login:
    | { __typename: "JWTs"; accessToken: string }
    | { __typename: "ObjectNotFoundError"; message: string }
    | { __typename: "TooManyRequestsError"; message: string }
    | { __typename: "UnauthorizedError"; message: string }
}

export const LoginDocument = gql`
  mutation Login($input: UserCredentialsIn!) {
    login(input: $input) {
      __typename
      ... on JWTs {
        accessToken
      }
      ... on ObjectNotFoundError {
        message
      }
      ... on UnauthorizedError {
        message
      }
      ... on TooManyRequestsError {
        message
      }
    }
  }
`

/**
 * __useLoginMutation__
 *
 * To run a mutation, you first call `useLoginMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useLoginMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useLoginMutation({
 *   variables: {
 *     input: // value for 'input'
 *   },
 * });
 */
export function useLoginMutation(
  options:
    | VueApolloComposable.UseMutationOptions<LoginMutation, LoginMutationVariables>
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<LoginMutation, LoginMutationVariables>
      > = {},
) {
  return VueApolloComposable.useMutation<LoginMutation, LoginMutationVariables>(
    LoginDocument,
    options,
  )
}
export type LoginMutationCompositionFunctionResult = VueApolloComposable.UseMutationReturn<
  LoginMutation,
  LoginMutationVariables
>
