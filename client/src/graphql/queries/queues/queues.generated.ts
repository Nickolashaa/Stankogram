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

export type QueueFieldsFragment = {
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

export type QueuesQueryVariables = Exact<{
  universityGroupId: number
}>

export type QueuesQuery = {
  queues: Array<{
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
  }>
}

export const QueueFieldsFragmentDoc = gql`
  fragment QueueFields on Queue {
    id
    universityGroupId
    title
    members {
      id
      position
      user {
        ...UserFields
      }
    }
  }
  ${UserFieldsFragmentDoc}
`
export const QueuesDocument = gql`
  query Queues($universityGroupId: Int!) {
    queues(universityGroupId: $universityGroupId) {
      ...QueueFields
    }
  }
  ${QueueFieldsFragmentDoc}
`

/**
 * __useQueuesQuery__
 *
 * To run a query within a Vue component, call `useQueuesQuery` and pass it any options that fit your needs.
 * When your component renders, `useQueuesQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param variables that will be passed into the query
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useQueuesQuery({
 *   universityGroupId: // value for 'universityGroupId'
 * });
 */
export function useQueuesQuery(
  variables:
    | QueuesQueryVariables
    | VueCompositionApi.Ref<QueuesQueryVariables>
    | ReactiveFunction<QueuesQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<QueuesQuery, QueuesQueryVariables>
    | VueCompositionApi.Ref<VueApolloComposable.UseQueryOptions<QueuesQuery, QueuesQueryVariables>>
    | ReactiveFunction<VueApolloComposable.UseQueryOptions<QueuesQuery, QueuesQueryVariables>> = {},
) {
  return VueApolloComposable.useQuery<QueuesQuery, QueuesQueryVariables>(
    QueuesDocument,
    variables,
    options,
  )
}
export function useQueuesLazyQuery(
  variables?:
    | QueuesQueryVariables
    | VueCompositionApi.Ref<QueuesQueryVariables>
    | ReactiveFunction<QueuesQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<QueuesQuery, QueuesQueryVariables>
    | VueCompositionApi.Ref<VueApolloComposable.UseQueryOptions<QueuesQuery, QueuesQueryVariables>>
    | ReactiveFunction<VueApolloComposable.UseQueryOptions<QueuesQuery, QueuesQueryVariables>> = {},
) {
  return VueApolloComposable.useLazyQuery<QueuesQuery, QueuesQueryVariables>(
    QueuesDocument,
    variables,
    options,
  )
}
export type QueuesQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  QueuesQuery,
  QueuesQueryVariables
>
