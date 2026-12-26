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
export type BasePaginationIn = {
  limit?: number | null | undefined
  offset?: number | null | undefined
}

export type EUserRole = "STUDENT" | "TEACHER"

export type UserFiltersIn = {
  isAdmin?: boolean | null | undefined
  isBlocked?: boolean | null | undefined
  role?: EUserRole | null | undefined
  searchQuery?: string | null | undefined
  universityGroupId?: number | null | undefined
}

export type StudentsQueryVariables = Exact<{
  pagination: Types.BasePaginationIn
  filters: Types.UserFiltersIn
}>

export type StudentsQuery = {
  users: {
    count: number
    users: Array<{
      id: number
      surname: string
      name: string
      patronymic: string | null
      email: string
      universityGroup: { id: number; title: string } | null
    }>
  }
}

export const StudentsDocument = gql`
  query Students($pagination: BasePaginationIn!, $filters: UserFiltersIn!) {
    users(pagination: $pagination, filters: $filters) {
      count
      users {
        id
        surname
        name
        patronymic
        email
        universityGroup {
          id
          title
        }
      }
    }
  }
`

/**
 * __useStudentsQuery__
 *
 * To run a query within a Vue component, call `useStudentsQuery` and pass it any options that fit your needs.
 * When your component renders, `useStudentsQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param variables that will be passed into the query
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useStudentsQuery({
 *   pagination: // value for 'pagination'
 *   filters: // value for 'filters'
 * });
 */
export function useStudentsQuery(
  variables:
    | StudentsQueryVariables
    | VueCompositionApi.Ref<StudentsQueryVariables>
    | ReactiveFunction<StudentsQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<StudentsQuery, StudentsQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<StudentsQuery, StudentsQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<StudentsQuery, StudentsQueryVariables>
      > = {},
) {
  return VueApolloComposable.useQuery<StudentsQuery, StudentsQueryVariables>(
    StudentsDocument,
    variables,
    options,
  )
}
export function useStudentsLazyQuery(
  variables?:
    | StudentsQueryVariables
    | VueCompositionApi.Ref<StudentsQueryVariables>
    | ReactiveFunction<StudentsQueryVariables>,
  options:
    | VueApolloComposable.UseQueryOptions<StudentsQuery, StudentsQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<StudentsQuery, StudentsQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<StudentsQuery, StudentsQueryVariables>
      > = {},
) {
  return VueApolloComposable.useLazyQuery<StudentsQuery, StudentsQueryVariables>(
    StudentsDocument,
    variables,
    options,
  )
}
export type StudentsQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  StudentsQuery,
  StudentsQueryVariables
>
