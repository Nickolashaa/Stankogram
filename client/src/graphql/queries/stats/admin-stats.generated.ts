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
export type EChatType = "PRIVATE" | "PUBLIC" | "UNIVERSITY"

export type AdminStatsQueryVariables = Exact<{
  timezone: string
  days: number
}>

export type AdminStatsQuery = {
  adminStats: {
    users: {
      total: number
      students: number
      teachers: number
      blocked: number
      withoutGroup: number
      online: number
    }
    chats: { public: number; university: number; private: number }
    messages: { total: number; today: number; week: number; activeUsersWeek: number }
    attachments: { count: number; totalSize: number }
    messagesByDay: Array<{ date: string; count: number }>
    topChats: Array<{
      chatId: number
      type: Types.EChatType
      title: string
      universityGroupTitle: string | null
      messages: number
    }>
  }
}

export const AdminStatsDocument = gql`
  query AdminStats($timezone: String!, $days: Int!) {
    adminStats(timezone: $timezone, days: $days) {
      users {
        total
        students
        teachers
        blocked
        withoutGroup
        online
      }
      chats {
        public
        university
        private
      }
      messages {
        total
        today
        week
        activeUsersWeek
      }
      attachments {
        count
        totalSize
      }
      messagesByDay {
        date
        count
      }
      topChats {
        chatId
        type
        title
        universityGroupTitle
        messages
      }
    }
  }
`

/**
 * __useAdminStatsQuery__
 *
 * To run a query within a Vue component, call `useAdminStatsQuery` and pass it any options that fit your needs.
 * When your component renders, `useAdminStatsQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param variables that will be passed into the query
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useAdminStatsQuery({
 *   timezone: // value for 'timezone'
 *   days: // value for 'days'
 * });
 */
export function useAdminStatsQuery(
  variables:
    | AdminStatsQueryVariables
    | VueCompositionApi.Ref<AdminStatsQueryVariables>
    | ReactiveFunction<AdminStatsQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<AdminStatsQuery, AdminStatsQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<AdminStatsQuery, AdminStatsQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<AdminStatsQuery, AdminStatsQueryVariables>
      > = {},
) {
  return VueApolloComposable.useQuery<AdminStatsQuery, AdminStatsQueryVariables>(
    AdminStatsDocument,
    variables,
    options,
  )
}
export function useAdminStatsLazyQuery(
  variables?:
    | AdminStatsQueryVariables
    | VueCompositionApi.Ref<AdminStatsQueryVariables>
    | ReactiveFunction<AdminStatsQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<AdminStatsQuery, AdminStatsQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<AdminStatsQuery, AdminStatsQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<AdminStatsQuery, AdminStatsQueryVariables>
      > = {},
) {
  return VueApolloComposable.useLazyQuery<AdminStatsQuery, AdminStatsQueryVariables>(
    AdminStatsDocument,
    variables,
    options,
  )
}
export type AdminStatsQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  AdminStatsQuery,
  AdminStatsQueryVariables
>
