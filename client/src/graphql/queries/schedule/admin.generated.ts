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
export type ScheduleTeacherDirectoryFragment = {
  scheduleTeachers: Array<{
    id: number | null
    name: string
    userId: number | null
    candidates: Array<number>
  }>
  scheduleTeacherAccounts: Array<{ id: number; name: string; email: string }>
}

export type ScheduleDirectoryQueryVariables = Exact<{ [key: string]: never }>

export type ScheduleDirectoryQuery = {
  scheduleSubjects: Array<string>
  universityGroups: Array<{ id: number; title: string }>
  scheduleLimits: { maxFiles: number; maxFileSize: number }
  scheduleTeachers: Array<{
    id: number | null
    name: string
    userId: number | null
    candidates: Array<number>
  }>
  scheduleTeacherAccounts: Array<{ id: number; name: string; email: string }>
}

export type ScheduleTeachersQueryVariables = Exact<{ [key: string]: never }>

export type ScheduleTeachersQuery = {
  scheduleTeachers: Array<{
    id: number | null
    name: string
    userId: number | null
    candidates: Array<number>
  }>
  scheduleTeacherAccounts: Array<{ id: number; name: string; email: string }>
}

export type ScheduleSubjectsQueryVariables = Exact<{ [key: string]: never }>

export type ScheduleSubjectsQuery = { scheduleSubjects: Array<string> }

export const ScheduleTeacherDirectoryFragmentDoc = gql`
  fragment ScheduleTeacherDirectory on Query {
    scheduleTeachers {
      id
      name
      userId
      candidates
    }
    scheduleTeacherAccounts {
      id
      name
      email
    }
  }
`
export const ScheduleDirectoryDocument = gql`
  query ScheduleDirectory {
    scheduleSubjects
    ...ScheduleTeacherDirectory
    universityGroups {
      id
      title
    }
    scheduleLimits {
      maxFiles
      maxFileSize
    }
  }
  ${ScheduleTeacherDirectoryFragmentDoc}
`

/**
 * __useScheduleDirectoryQuery__
 *
 * To run a query within a Vue component, call `useScheduleDirectoryQuery` and pass it any options that fit your needs.
 * When your component renders, `useScheduleDirectoryQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useScheduleDirectoryQuery();
 */
export function useScheduleDirectoryQuery(
  options:
    | VueApolloComposable.UseQueryOptions<ScheduleDirectoryQuery, ScheduleDirectoryQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<ScheduleDirectoryQuery, ScheduleDirectoryQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<ScheduleDirectoryQuery, ScheduleDirectoryQueryVariables>
      > = {},
) {
  return VueApolloComposable.useQuery<ScheduleDirectoryQuery, ScheduleDirectoryQueryVariables>(
    ScheduleDirectoryDocument,
    {},
    options,
  )
}
export function useScheduleDirectoryLazyQuery(
  options:
    | VueApolloComposable.UseQueryOptions<ScheduleDirectoryQuery, ScheduleDirectoryQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<ScheduleDirectoryQuery, ScheduleDirectoryQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<ScheduleDirectoryQuery, ScheduleDirectoryQueryVariables>
      > = {},
) {
  return VueApolloComposable.useLazyQuery<ScheduleDirectoryQuery, ScheduleDirectoryQueryVariables>(
    ScheduleDirectoryDocument,
    {},
    options,
  )
}
export type ScheduleDirectoryQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  ScheduleDirectoryQuery,
  ScheduleDirectoryQueryVariables
>
export const ScheduleTeachersDocument = gql`
  query ScheduleTeachers {
    ...ScheduleTeacherDirectory
  }
  ${ScheduleTeacherDirectoryFragmentDoc}
`

/**
 * __useScheduleTeachersQuery__
 *
 * To run a query within a Vue component, call `useScheduleTeachersQuery` and pass it any options that fit your needs.
 * When your component renders, `useScheduleTeachersQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useScheduleTeachersQuery();
 */
export function useScheduleTeachersQuery(
  options:
    | VueApolloComposable.UseQueryOptions<ScheduleTeachersQuery, ScheduleTeachersQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<ScheduleTeachersQuery, ScheduleTeachersQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<ScheduleTeachersQuery, ScheduleTeachersQueryVariables>
      > = {},
) {
  return VueApolloComposable.useQuery<ScheduleTeachersQuery, ScheduleTeachersQueryVariables>(
    ScheduleTeachersDocument,
    {},
    options,
  )
}
export function useScheduleTeachersLazyQuery(
  options:
    | VueApolloComposable.UseQueryOptions<ScheduleTeachersQuery, ScheduleTeachersQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<ScheduleTeachersQuery, ScheduleTeachersQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<ScheduleTeachersQuery, ScheduleTeachersQueryVariables>
      > = {},
) {
  return VueApolloComposable.useLazyQuery<ScheduleTeachersQuery, ScheduleTeachersQueryVariables>(
    ScheduleTeachersDocument,
    {},
    options,
  )
}
export type ScheduleTeachersQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  ScheduleTeachersQuery,
  ScheduleTeachersQueryVariables
>
export const ScheduleSubjectsDocument = gql`
  query ScheduleSubjects {
    scheduleSubjects
  }
`

/**
 * __useScheduleSubjectsQuery__
 *
 * To run a query within a Vue component, call `useScheduleSubjectsQuery` and pass it any options that fit your needs.
 * When your component renders, `useScheduleSubjectsQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useScheduleSubjectsQuery();
 */
export function useScheduleSubjectsQuery(
  options:
    | VueApolloComposable.UseQueryOptions<ScheduleSubjectsQuery, ScheduleSubjectsQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<ScheduleSubjectsQuery, ScheduleSubjectsQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<ScheduleSubjectsQuery, ScheduleSubjectsQueryVariables>
      > = {},
) {
  return VueApolloComposable.useQuery<ScheduleSubjectsQuery, ScheduleSubjectsQueryVariables>(
    ScheduleSubjectsDocument,
    {},
    options,
  )
}
export function useScheduleSubjectsLazyQuery(
  options:
    | VueApolloComposable.UseQueryOptions<ScheduleSubjectsQuery, ScheduleSubjectsQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<ScheduleSubjectsQuery, ScheduleSubjectsQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<ScheduleSubjectsQuery, ScheduleSubjectsQueryVariables>
      > = {},
) {
  return VueApolloComposable.useLazyQuery<ScheduleSubjectsQuery, ScheduleSubjectsQueryVariables>(
    ScheduleSubjectsDocument,
    {},
    options,
  )
}
export type ScheduleSubjectsQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  ScheduleSubjectsQuery,
  ScheduleSubjectsQueryVariables
>
