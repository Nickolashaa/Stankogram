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
export type PinMessageMutationVariables = Exact<{
  messageId: number
}>

export type PinMessageMutation = { pinMessage: { id: number; pinnedAt: string | null } }

export type UnpinMessageMutationVariables = Exact<{
  messageId: number
}>

export type UnpinMessageMutation = { unpinMessage: { id: number; pinnedAt: string | null } }

export const PinMessageDocument = gql`
  mutation PinMessage($messageId: Int!) {
    pinMessage(messageId: $messageId) {
      id
      pinnedAt
    }
  }
`

/**
 * __usePinMessageMutation__
 *
 * To run a mutation, you first call `usePinMessageMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `usePinMessageMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = usePinMessageMutation({
 *   variables: {
 *     messageId: // value for 'messageId'
 *   },
 * });
 */
export function usePinMessageMutation(
  options:
    | VueApolloComposable.UseMutationOptions<PinMessageMutation, PinMessageMutationVariables>
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<PinMessageMutation, PinMessageMutationVariables>
      > = {},
) {
  return VueApolloComposable.useMutation<PinMessageMutation, PinMessageMutationVariables>(
    PinMessageDocument,
    options,
  )
}
export type PinMessageMutationCompositionFunctionResult = VueApolloComposable.UseMutationReturn<
  PinMessageMutation,
  PinMessageMutationVariables
>
export const UnpinMessageDocument = gql`
  mutation UnpinMessage($messageId: Int!) {
    unpinMessage(messageId: $messageId) {
      id
      pinnedAt
    }
  }
`

/**
 * __useUnpinMessageMutation__
 *
 * To run a mutation, you first call `useUnpinMessageMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useUnpinMessageMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useUnpinMessageMutation({
 *   variables: {
 *     messageId: // value for 'messageId'
 *   },
 * });
 */
export function useUnpinMessageMutation(
  options:
    | VueApolloComposable.UseMutationOptions<UnpinMessageMutation, UnpinMessageMutationVariables>
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<UnpinMessageMutation, UnpinMessageMutationVariables>
      > = {},
) {
  return VueApolloComposable.useMutation<UnpinMessageMutation, UnpinMessageMutationVariables>(
    UnpinMessageDocument,
    options,
  )
}
export type UnpinMessageMutationCompositionFunctionResult = VueApolloComposable.UseMutationReturn<
  UnpinMessageMutation,
  UnpinMessageMutationVariables
>
