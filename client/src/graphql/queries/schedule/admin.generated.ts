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

export type ScheduleTeacherFieldsFragment = {
  id: number | null
  name: string
  subject: string
  subjectId: number | null
  userId: number | null
  candidates: Array<number>
}

export type ScheduleAccountFieldsFragment = { id: number; name: string; email: string }

export type ScheduleDirectoryQueryVariables = Exact<{ [key: string]: never }>

export type ScheduleDirectoryQuery = {
  scheduleSubjects: Array<string>
  scheduleTeachers: Array<{ name: string }>
  scheduleTeacherAccounts: Array<{ id: number; name: string; email: string }>
  universityGroups: Array<{ id: number; title: string }>
  scheduleLimits: { maxFiles: number; maxFileSize: number }
}

export type ScheduleTeachersQueryVariables = Exact<{
  searchQuery?: string | null | undefined
  onlyWithoutAccount: boolean
}>

export type ScheduleTeachersQuery = {
  scheduleTeachers: Array<{
    id: number | null
    name: string
    subject: string
    subjectId: number | null
    userId: number | null
    candidates: Array<number>
  }>
}

export type ScheduleTeacherAccountsQueryVariables = Exact<{ [key: string]: never }>

export type ScheduleTeacherAccountsQuery = {
  scheduleTeacherAccounts: Array<{ id: number; name: string; email: string }>
}

export type ScheduleSubjectsQueryVariables = Exact<{
  searchQuery?: string | null | undefined
}>

export type ScheduleSubjectsQuery = { scheduleSubjects: Array<string> }

export type ScheduledGroupIdsQueryVariables = Exact<{
  year: number
  term: Types.ScheduleTerm
}>

export type ScheduledGroupIdsQuery = { scheduledGroupIds: Array<number> }

export const ScheduleTeacherFieldsFragmentDoc = gql`
  fragment ScheduleTeacherFields on TeacherMatch {
    id
    name
    subject
    subjectId
    userId
    candidates
  }
`
export const ScheduleAccountFieldsFragmentDoc = gql`
  fragment ScheduleAccountFields on TeacherAccount {
    id
    name
    email
  }
`
export const ScheduleDirectoryDocument = gql`
  query ScheduleDirectory {
    scheduleSubjects
    scheduleTeachers {
      name
    }
    scheduleTeacherAccounts {
      ...ScheduleAccountFields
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
  ${ScheduleAccountFieldsFragmentDoc}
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
  query ScheduleTeachers($searchQuery: String, $onlyWithoutAccount: Boolean!) {
    scheduleTeachers(searchQuery: $searchQuery, onlyWithoutAccount: $onlyWithoutAccount) {
      ...ScheduleTeacherFields
    }
  }
  ${ScheduleTeacherFieldsFragmentDoc}
`

/**
 * __useScheduleTeachersQuery__
 *
 * To run a query within a Vue component, call `useScheduleTeachersQuery` and pass it any options that fit your needs.
 * When your component renders, `useScheduleTeachersQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param variables that will be passed into the query
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useScheduleTeachersQuery({
 *   searchQuery: // value for 'searchQuery'
 *   onlyWithoutAccount: // value for 'onlyWithoutAccount'
 * });
 */
export function useScheduleTeachersQuery(
  variables:
    | ScheduleTeachersQueryVariables
    | VueCompositionApi.Ref<ScheduleTeachersQueryVariables>
    | ReactiveFunction<ScheduleTeachersQueryVariables>,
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
    variables,
    options,
  )
}
export function useScheduleTeachersLazyQuery(
  variables?:
    | ScheduleTeachersQueryVariables
    | VueCompositionApi.Ref<ScheduleTeachersQueryVariables>
    | ReactiveFunction<ScheduleTeachersQueryVariables>,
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
    variables,
    options,
  )
}
export type ScheduleTeachersQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  ScheduleTeachersQuery,
  ScheduleTeachersQueryVariables
>
export const ScheduleTeacherAccountsDocument = gql`
  query ScheduleTeacherAccounts {
    scheduleTeacherAccounts {
      ...ScheduleAccountFields
    }
  }
  ${ScheduleAccountFieldsFragmentDoc}
`

/**
 * __useScheduleTeacherAccountsQuery__
 *
 * To run a query within a Vue component, call `useScheduleTeacherAccountsQuery` and pass it any options that fit your needs.
 * When your component renders, `useScheduleTeacherAccountsQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useScheduleTeacherAccountsQuery();
 */
export function useScheduleTeacherAccountsQuery(
  options:
    | VueApolloComposable.UseQueryOptions<
        ScheduleTeacherAccountsQuery,
        ScheduleTeacherAccountsQueryVariables
      >
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<
          ScheduleTeacherAccountsQuery,
          ScheduleTeacherAccountsQueryVariables
        >
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<
          ScheduleTeacherAccountsQuery,
          ScheduleTeacherAccountsQueryVariables
        >
      > = {},
) {
  return VueApolloComposable.useQuery<
    ScheduleTeacherAccountsQuery,
    ScheduleTeacherAccountsQueryVariables
  >(ScheduleTeacherAccountsDocument, {}, options)
}
export function useScheduleTeacherAccountsLazyQuery(
  options:
    | VueApolloComposable.UseQueryOptions<
        ScheduleTeacherAccountsQuery,
        ScheduleTeacherAccountsQueryVariables
      >
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<
          ScheduleTeacherAccountsQuery,
          ScheduleTeacherAccountsQueryVariables
        >
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<
          ScheduleTeacherAccountsQuery,
          ScheduleTeacherAccountsQueryVariables
        >
      > = {},
) {
  return VueApolloComposable.useLazyQuery<
    ScheduleTeacherAccountsQuery,
    ScheduleTeacherAccountsQueryVariables
  >(ScheduleTeacherAccountsDocument, {}, options)
}
export type ScheduleTeacherAccountsQueryCompositionFunctionResult =
  VueApolloComposable.UseQueryReturn<
    ScheduleTeacherAccountsQuery,
    ScheduleTeacherAccountsQueryVariables
  >
export const ScheduleSubjectsDocument = gql`
  query ScheduleSubjects($searchQuery: String) {
    scheduleSubjects(searchQuery: $searchQuery)
  }
`

/**
 * __useScheduleSubjectsQuery__
 *
 * To run a query within a Vue component, call `useScheduleSubjectsQuery` and pass it any options that fit your needs.
 * When your component renders, `useScheduleSubjectsQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param variables that will be passed into the query
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useScheduleSubjectsQuery({
 *   searchQuery: // value for 'searchQuery'
 * });
 */
export function useScheduleSubjectsQuery(
  variables:
    | ScheduleSubjectsQueryVariables
    | VueCompositionApi.Ref<ScheduleSubjectsQueryVariables>
    | ReactiveFunction<ScheduleSubjectsQueryVariables> = {},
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
    variables,
    options,
  )
}
export function useScheduleSubjectsLazyQuery(
  variables:
    | ScheduleSubjectsQueryVariables
    | VueCompositionApi.Ref<ScheduleSubjectsQueryVariables>
    | ReactiveFunction<ScheduleSubjectsQueryVariables> = {},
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
    variables,
    options,
  )
}
export type ScheduleSubjectsQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  ScheduleSubjectsQuery,
  ScheduleSubjectsQueryVariables
>
export const ScheduledGroupIdsDocument = gql`
  query ScheduledGroupIds($year: Int!, $term: ScheduleTerm!) {
    scheduledGroupIds(year: $year, term: $term)
  }
`

/**
 * __useScheduledGroupIdsQuery__
 *
 * To run a query within a Vue component, call `useScheduledGroupIdsQuery` and pass it any options that fit your needs.
 * When your component renders, `useScheduledGroupIdsQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param variables that will be passed into the query
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useScheduledGroupIdsQuery({
 *   year: // value for 'year'
 *   term: // value for 'term'
 * });
 */
export function useScheduledGroupIdsQuery(
  variables:
    | ScheduledGroupIdsQueryVariables
    | VueCompositionApi.Ref<ScheduledGroupIdsQueryVariables>
    | ReactiveFunction<ScheduledGroupIdsQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<ScheduledGroupIdsQuery, ScheduledGroupIdsQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<ScheduledGroupIdsQuery, ScheduledGroupIdsQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<ScheduledGroupIdsQuery, ScheduledGroupIdsQueryVariables>
      > = {},
) {
  return VueApolloComposable.useQuery<ScheduledGroupIdsQuery, ScheduledGroupIdsQueryVariables>(
    ScheduledGroupIdsDocument,
    variables,
    options,
  )
}
export function useScheduledGroupIdsLazyQuery(
  variables?:
    | ScheduledGroupIdsQueryVariables
    | VueCompositionApi.Ref<ScheduledGroupIdsQueryVariables>
    | ReactiveFunction<ScheduledGroupIdsQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<ScheduledGroupIdsQuery, ScheduledGroupIdsQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<ScheduledGroupIdsQuery, ScheduledGroupIdsQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<ScheduledGroupIdsQuery, ScheduledGroupIdsQueryVariables>
      > = {},
) {
  return VueApolloComposable.useLazyQuery<ScheduledGroupIdsQuery, ScheduledGroupIdsQueryVariables>(
    ScheduledGroupIdsDocument,
    variables,
    options,
  )
}
export type ScheduledGroupIdsQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  ScheduledGroupIdsQuery,
  ScheduledGroupIdsQueryVariables
>
