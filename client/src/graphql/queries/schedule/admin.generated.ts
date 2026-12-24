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
export type ScheduleTerm = "AUTUMN" | "SPRING"

export type ScheduleDirectoryQueryVariables = Exact<{ [key: string]: never }>

export type ScheduleDirectoryQuery = {
  scheduleSubjects: Array<string>
  scheduleTeachers: Array<{
    id: number | null
    name: string
    userId: number | null
    candidates: Array<number>
  }>
  scheduleTeacherAccounts: Array<{ id: number; name: string; email: string }>
  universityGroups: Array<{ id: number; title: string }>
  scheduleLimits: { maxFiles: number; maxFileSize: number }
}

export type ScheduleImportHistoryQueryVariables = Exact<{
  offset: number
}>

export type ScheduleImportHistoryQuery = {
  scheduleImportHistory: Array<{
    id: number
    adminId: number | null
    updatedAt: string
    year: number
    term: Types.ScheduleTerm
    status: string
    report: {
      newSubjects: Array<string>
      newGroups: Array<string>
      createdLessons: number
      deletedLessons: number
      teachers: Array<{
        name: string
        id: number | null
        userId: number | null
        previousUserId: number | null
      }>
      files: Array<{
        filename: string
        group: string
        total: number
        added: number
        changed: number
        removed: number
        errors: Array<string>
        warnings: Array<string>
        conflicts: Array<string>
        differences: Array<string>
      }>
    }
  }>
}

export const ScheduleDirectoryDocument = gql`
  query ScheduleDirectory {
    scheduleSubjects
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
    universityGroups {
      id
      title
    }
    scheduleLimits {
      maxFiles
      maxFileSize
    }
  }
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
export const ScheduleImportHistoryDocument = gql`
  query ScheduleImportHistory($offset: Int!) {
    scheduleImportHistory(offset: $offset) {
      id
      adminId
      updatedAt
      year
      term
      status
      report {
        newSubjects
        newGroups
        createdLessons
        deletedLessons
        teachers {
          name
          id
          userId
          previousUserId
        }
        files {
          filename
          group
          total
          added
          changed
          removed
          errors
          warnings
          conflicts
          differences
        }
      }
    }
  }
`

/**
 * __useScheduleImportHistoryQuery__
 *
 * To run a query within a Vue component, call `useScheduleImportHistoryQuery` and pass it any options that fit your needs.
 * When your component renders, `useScheduleImportHistoryQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param variables that will be passed into the query
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useScheduleImportHistoryQuery({
 *   offset: // value for 'offset'
 * });
 */
export function useScheduleImportHistoryQuery(
  variables:
    | ScheduleImportHistoryQueryVariables
    | VueCompositionApi.Ref<ScheduleImportHistoryQueryVariables>
    | ReactiveFunction<ScheduleImportHistoryQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<
        ScheduleImportHistoryQuery,
        ScheduleImportHistoryQueryVariables
      >
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<
          ScheduleImportHistoryQuery,
          ScheduleImportHistoryQueryVariables
        >
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<
          ScheduleImportHistoryQuery,
          ScheduleImportHistoryQueryVariables
        >
      > = {},
) {
  return VueApolloComposable.useQuery<
    ScheduleImportHistoryQuery,
    ScheduleImportHistoryQueryVariables
  >(ScheduleImportHistoryDocument, variables, options)
}
export function useScheduleImportHistoryLazyQuery(
  variables?:
    | ScheduleImportHistoryQueryVariables
    | VueCompositionApi.Ref<ScheduleImportHistoryQueryVariables>
    | ReactiveFunction<ScheduleImportHistoryQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<
        ScheduleImportHistoryQuery,
        ScheduleImportHistoryQueryVariables
      >
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<
          ScheduleImportHistoryQuery,
          ScheduleImportHistoryQueryVariables
        >
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<
          ScheduleImportHistoryQuery,
          ScheduleImportHistoryQueryVariables
        >
      > = {},
) {
  return VueApolloComposable.useLazyQuery<
    ScheduleImportHistoryQuery,
    ScheduleImportHistoryQueryVariables
  >(ScheduleImportHistoryDocument, variables, options)
}
export type ScheduleImportHistoryQueryCompositionFunctionResult =
  VueApolloComposable.UseQueryReturn<
    ScheduleImportHistoryQuery,
    ScheduleImportHistoryQueryVariables
  >
