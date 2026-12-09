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
export type UniversityGroupsQueryVariables = Exact<{ [key: string]: never }>

export type UniversityGroupsQuery = { universityGroups: Array<{ id: number; title: string }> }

export const UniversityGroupsDocument = gql`
  query UniversityGroups {
    universityGroups {
      id
      title
    }
  }
`

/**
 * __useUniversityGroupsQuery__
 *
 * To run a query within a Vue component, call `useUniversityGroupsQuery` and pass it any options that fit your needs.
 * When your component renders, `useUniversityGroupsQuery` returns an object from Apollo Client that contains result, loading and error properties
 * you can use to render your UI.
 *
 * @param options that will be passed into the query, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/query.html#options;
 *
 * @example
 * const { result, loading, error } = useUniversityGroupsQuery();
 */
export function useUniversityGroupsQuery(
  options:
    | VueApolloComposable.UseQueryOptions<UniversityGroupsQuery, UniversityGroupsQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<UniversityGroupsQuery, UniversityGroupsQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<UniversityGroupsQuery, UniversityGroupsQueryVariables>
      > = {},
) {
  return VueApolloComposable.useQuery<UniversityGroupsQuery, UniversityGroupsQueryVariables>(
    UniversityGroupsDocument,
    {},
    options,
  )
}
export function useUniversityGroupsLazyQuery(
  options:
    | VueApolloComposable.UseQueryOptions<UniversityGroupsQuery, UniversityGroupsQueryVariables>
    | VueCompositionApi.Ref<
        VueApolloComposable.UseQueryOptions<UniversityGroupsQuery, UniversityGroupsQueryVariables>
      >
    | ReactiveFunction<
        VueApolloComposable.UseQueryOptions<UniversityGroupsQuery, UniversityGroupsQueryVariables>
      > = {},
) {
  return VueApolloComposable.useLazyQuery<UniversityGroupsQuery, UniversityGroupsQueryVariables>(
    UniversityGroupsDocument,
    {},
    options,
  )
}
export type UniversityGroupsQueryCompositionFunctionResult = VueApolloComposable.UseQueryReturn<
  UniversityGroupsQuery,
  UniversityGroupsQueryVariables
>
