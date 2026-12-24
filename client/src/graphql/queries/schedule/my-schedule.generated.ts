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
export type MyScheduleQueryVariables = Exact<{
  start: string
  end: string
}>

export type MyScheduleQuery = {
  mySchedule: {
    available: boolean
    lessons: Array<{
      id: number
      day: string
      start: string
      end: string
      first: number
      last: number
      subject: string
      teacher: string
      kind: string
      format: string
      room: string
      subgroup: string
      groups: Array<string>
    }>
  }
}

export const MyScheduleDocument = gql`
  query MySchedule($start: Date!, $end: Date!) {
    mySchedule(start: $start, end: $end) {
      available
      lessons {
        id
        day
        start
        end
        first
        last
        subject
        teacher
        kind
        format
        room
        subgroup
        groups
      }
    }
  }
`

/**
 * __useMyScheduleQuery__
 *
 * To run a query within a Vue component, call `useMyScheduleQuery` and pass it any options that fit your needs.
 * When your component renders, `useMyScheduleQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param variables that will be passed into the query
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useMyScheduleQuery({
 *   start: // value for 'start'
 *   end: // value for 'end'
 * });
 */
export function useMyScheduleQuery(
  variables:
    | MyScheduleQueryVariables
    | VueCompositionApi.Ref<MyScheduleQueryVariables>
    | ReactiveFunction<MyScheduleQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<MyScheduleQuery, MyScheduleQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<MyScheduleQuery, MyScheduleQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<MyScheduleQuery, MyScheduleQueryVariables>
      > = {},
) {
  return VueApolloComposable.useQuery<MyScheduleQuery, MyScheduleQueryVariables>(
    MyScheduleDocument,
    variables,
    options,
  )
}
export function useMyScheduleLazyQuery(
  variables?:
    | MyScheduleQueryVariables
    | VueCompositionApi.Ref<MyScheduleQueryVariables>
    | ReactiveFunction<MyScheduleQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<MyScheduleQuery, MyScheduleQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<MyScheduleQuery, MyScheduleQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<MyScheduleQuery, MyScheduleQueryVariables>
      > = {},
) {
  return VueApolloComposable.useLazyQuery<MyScheduleQuery, MyScheduleQueryVariables>(
    MyScheduleDocument,
    variables,
    options,
  )
}
export type MyScheduleQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  MyScheduleQuery,
  MyScheduleQueryVariables
>
