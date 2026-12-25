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
export type GroupCorrection = {
  fileId: number
  group: string
}

export type RecordCorrection = {
  fileId: number
  first: number
  index: number
  kind: string
  last: number
  room: string
  rule: string
  subgroup: string
  subject: string
  teacher: string
}

export type ScheduleTerm = "AUTUMN" | "SPRING"

export type TeacherChoice = {
  name: string
  subject: string
  userId?: number | null | undefined
}

export type ScheduleReportFragment = {
  id: number
  revision: number
  newSubjects: Array<string>
  newGroups: Array<string>
  createdLessons: number
  deletedLessons: number
  teachers: Array<{
    id: number | null
    name: string
    subject: string
    subjectId: number | null
    isNew: boolean
    userId: number | null
    candidates: Array<number>
    previousUserId: number | null
  }>
  files: Array<{
    fileId: number
    filename: string
    group: string
    groupId: number | null
    version: number
    total: number
    added: number
    changed: number
    removed: number
    errors: Array<string>
    warnings: Array<string>
    conflicts: Array<string>
    differences: Array<string>
    records: Array<{
      raw: string
      day: number
      first: number
      last: number
      subject: string
      teacher: string
      kind: string
      subgroup: string
      room: string
      rule: string
      error: string
    }>
  }>
}

export type ScheduleImportPreviewMutationVariables = Exact<{
  year: number
  term: Types.ScheduleTerm
  files: Array<File> | File
}>

export type ScheduleImportPreviewMutation = {
  scheduleImportPreview: {
    id: number
    revision: number
    newSubjects: Array<string>
    newGroups: Array<string>
    createdLessons: number
    deletedLessons: number
    teachers: Array<{
      id: number | null
      name: string
      subject: string
      subjectId: number | null
      isNew: boolean
      userId: number | null
      candidates: Array<number>
      previousUserId: number | null
    }>
    files: Array<{
      fileId: number
      filename: string
      group: string
      groupId: number | null
      version: number
      total: number
      added: number
      changed: number
      removed: number
      errors: Array<string>
      warnings: Array<string>
      conflicts: Array<string>
      differences: Array<string>
      records: Array<{
        raw: string
        day: number
        first: number
        last: number
        subject: string
        teacher: string
        kind: string
        subgroup: string
        room: string
        rule: string
        error: string
      }>
    }>
  }
}

export type ScheduleImportReviewMutationVariables = Exact<{
  id: number
  revision: number
  groups: Array<Types.GroupCorrection> | Types.GroupCorrection
  edits: Array<Types.RecordCorrection> | Types.RecordCorrection
  teachers: Array<Types.TeacherChoice> | Types.TeacherChoice
}>

export type ScheduleImportReviewMutation = {
  scheduleImportReview: {
    id: number
    revision: number
    newSubjects: Array<string>
    newGroups: Array<string>
    createdLessons: number
    deletedLessons: number
    teachers: Array<{
      id: number | null
      name: string
      subject: string
      subjectId: number | null
      isNew: boolean
      userId: number | null
      candidates: Array<number>
      previousUserId: number | null
    }>
    files: Array<{
      fileId: number
      filename: string
      group: string
      groupId: number | null
      version: number
      total: number
      added: number
      changed: number
      removed: number
      errors: Array<string>
      warnings: Array<string>
      conflicts: Array<string>
      differences: Array<string>
      records: Array<{
        raw: string
        day: number
        first: number
        last: number
        subject: string
        teacher: string
        kind: string
        subgroup: string
        room: string
        rule: string
        error: string
      }>
    }>
  }
}

export type ScheduleImportConfirmMutationVariables = Exact<{
  id: number
  revision: number
  approveCreation: boolean
  approveRemoval: boolean
  acceptConflicts: boolean
}>

export type ScheduleImportConfirmMutation = {
  scheduleImportConfirm: {
    id: number
    revision: number
    newSubjects: Array<string>
    newGroups: Array<string>
    createdLessons: number
    deletedLessons: number
    teachers: Array<{
      id: number | null
      name: string
      subject: string
      subjectId: number | null
      isNew: boolean
      userId: number | null
      candidates: Array<number>
      previousUserId: number | null
    }>
    files: Array<{
      fileId: number
      filename: string
      group: string
      groupId: number | null
      version: number
      total: number
      added: number
      changed: number
      removed: number
      errors: Array<string>
      warnings: Array<string>
      conflicts: Array<string>
      differences: Array<string>
      records: Array<{
        raw: string
        day: number
        first: number
        last: number
        subject: string
        teacher: string
        kind: string
        subgroup: string
        room: string
        rule: string
        error: string
      }>
    }>
  }
}

export type ScheduleImportCancelMutationVariables = Exact<{
  id: number
  revision: number
}>

export type ScheduleImportCancelMutation = { scheduleImportCancel: boolean }

export type ScheduleTeacherLinkMutationVariables = Exact<{
  id: number
  subjectId: number
  userId?: number | null | undefined
}>

export type ScheduleTeacherLinkMutation = { scheduleTeacherLink: boolean }

export const ScheduleReportFragmentDoc = gql`
  fragment ScheduleReport on ImportReport {
    id
    revision
    newSubjects
    newGroups
    createdLessons
    deletedLessons
    teachers {
      id
      name
      subject
      subjectId
      isNew
      userId
      candidates
      previousUserId
    }
    files {
      fileId
      filename
      group
      groupId
      version
      total
      added
      changed
      removed
      errors
      warnings
      conflicts
      differences
      records {
        raw
        day
        first
        last
        subject
        teacher
        kind
        subgroup
        room
        rule
        error
      }
    }
  }
`
export const ScheduleImportPreviewDocument = gql`
  mutation ScheduleImportPreview($year: Int!, $term: ScheduleTerm!, $files: [Upload!]!) {
    scheduleImportPreview(year: $year, term: $term, files: $files) {
      ...ScheduleReport
    }
  }
  ${ScheduleReportFragmentDoc}
`

/**
 * __useScheduleImportPreviewMutation__
 *
 * To run a mutation, you first call `useScheduleImportPreviewMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useScheduleImportPreviewMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useScheduleImportPreviewMutation({
 *   variables: {
 *     year: // value for 'year'
 *     term: // value for 'term'
 *     files: // value for 'files'
 *   },
 * });
 */
export function useScheduleImportPreviewMutation(
  options:
    | VueApolloComposable.UseMutationOptions<
        ScheduleImportPreviewMutation,
        ScheduleImportPreviewMutationVariables
      >
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<
          ScheduleImportPreviewMutation,
          ScheduleImportPreviewMutationVariables
        >
      > = {},
) {
  return VueApolloComposable.useMutation<
    ScheduleImportPreviewMutation,
    ScheduleImportPreviewMutationVariables
  >(ScheduleImportPreviewDocument, options)
}
export type ScheduleImportPreviewMutationCompositionFunctionResult =
  VueApolloComposable.UseMutationReturn<
    ScheduleImportPreviewMutation,
    ScheduleImportPreviewMutationVariables
  >
export const ScheduleImportReviewDocument = gql`
  mutation ScheduleImportReview(
    $id: Int!
    $revision: Int!
    $groups: [GroupCorrection!]!
    $edits: [RecordCorrection!]!
    $teachers: [TeacherChoice!]!
  ) {
    scheduleImportReview(
      id: $id
      revision: $revision
      groups: $groups
      edits: $edits
      teachers: $teachers
    ) {
      ...ScheduleReport
    }
  }
  ${ScheduleReportFragmentDoc}
`

/**
 * __useScheduleImportReviewMutation__
 *
 * To run a mutation, you first call `useScheduleImportReviewMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useScheduleImportReviewMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useScheduleImportReviewMutation({
 *   variables: {
 *     id: // value for 'id'
 *     revision: // value for 'revision'
 *     groups: // value for 'groups'
 *     edits: // value for 'edits'
 *     teachers: // value for 'teachers'
 *   },
 * });
 */
export function useScheduleImportReviewMutation(
  options:
    | VueApolloComposable.UseMutationOptions<
        ScheduleImportReviewMutation,
        ScheduleImportReviewMutationVariables
      >
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<
          ScheduleImportReviewMutation,
          ScheduleImportReviewMutationVariables
        >
      > = {},
) {
  return VueApolloComposable.useMutation<
    ScheduleImportReviewMutation,
    ScheduleImportReviewMutationVariables
  >(ScheduleImportReviewDocument, options)
}
export type ScheduleImportReviewMutationCompositionFunctionResult =
  VueApolloComposable.UseMutationReturn<
    ScheduleImportReviewMutation,
    ScheduleImportReviewMutationVariables
  >
export const ScheduleImportConfirmDocument = gql`
  mutation ScheduleImportConfirm(
    $id: Int!
    $revision: Int!
    $approveCreation: Boolean!
    $approveRemoval: Boolean!
    $acceptConflicts: Boolean!
  ) {
    scheduleImportConfirm(
      id: $id
      revision: $revision
      approveCreation: $approveCreation
      approveRemoval: $approveRemoval
      acceptConflicts: $acceptConflicts
    ) {
      ...ScheduleReport
    }
  }
  ${ScheduleReportFragmentDoc}
`

/**
 * __useScheduleImportConfirmMutation__
 *
 * To run a mutation, you first call `useScheduleImportConfirmMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useScheduleImportConfirmMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useScheduleImportConfirmMutation({
 *   variables: {
 *     id: // value for 'id'
 *     revision: // value for 'revision'
 *     approveCreation: // value for 'approveCreation'
 *     approveRemoval: // value for 'approveRemoval'
 *     acceptConflicts: // value for 'acceptConflicts'
 *   },
 * });
 */
export function useScheduleImportConfirmMutation(
  options:
    | VueApolloComposable.UseMutationOptions<
        ScheduleImportConfirmMutation,
        ScheduleImportConfirmMutationVariables
      >
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<
          ScheduleImportConfirmMutation,
          ScheduleImportConfirmMutationVariables
        >
      > = {},
) {
  return VueApolloComposable.useMutation<
    ScheduleImportConfirmMutation,
    ScheduleImportConfirmMutationVariables
  >(ScheduleImportConfirmDocument, options)
}
export type ScheduleImportConfirmMutationCompositionFunctionResult =
  VueApolloComposable.UseMutationReturn<
    ScheduleImportConfirmMutation,
    ScheduleImportConfirmMutationVariables
  >
export const ScheduleImportCancelDocument = gql`
  mutation ScheduleImportCancel($id: Int!, $revision: Int!) {
    scheduleImportCancel(id: $id, revision: $revision)
  }
`

/**
 * __useScheduleImportCancelMutation__
 *
 * To run a mutation, you first call `useScheduleImportCancelMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useScheduleImportCancelMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useScheduleImportCancelMutation({
 *   variables: {
 *     id: // value for 'id'
 *     revision: // value for 'revision'
 *   },
 * });
 */
export function useScheduleImportCancelMutation(
  options:
    | VueApolloComposable.UseMutationOptions<
        ScheduleImportCancelMutation,
        ScheduleImportCancelMutationVariables
      >
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<
          ScheduleImportCancelMutation,
          ScheduleImportCancelMutationVariables
        >
      > = {},
) {
  return VueApolloComposable.useMutation<
    ScheduleImportCancelMutation,
    ScheduleImportCancelMutationVariables
  >(ScheduleImportCancelDocument, options)
}
export type ScheduleImportCancelMutationCompositionFunctionResult =
  VueApolloComposable.UseMutationReturn<
    ScheduleImportCancelMutation,
    ScheduleImportCancelMutationVariables
  >
export const ScheduleTeacherLinkDocument = gql`
  mutation ScheduleTeacherLink($id: Int!, $subjectId: Int!, $userId: Int) {
    scheduleTeacherLink(id: $id, subjectId: $subjectId, userId: $userId)
  }
`

/**
 * __useScheduleTeacherLinkMutation__
 *
 * To run a mutation, you first call `useScheduleTeacherLinkMutation` within a Vue component and pass it any options that fit your needs.
 * When your component renders, `useScheduleTeacherLinkMutation` returns an object that includes:
 * - A mutate function that you can call at any time to execute the mutation
 * - Several other properties: https://v4.apollo.vuejs.org/api/use-mutation.html#return
 *
 * @param options that will be passed into the mutation, supported options are listed on: https://v4.apollo.vuejs.org/guide-composable/mutation.html#options;
 *
 * @example
 * const { mutate, loading, error, onDone } = useScheduleTeacherLinkMutation({
 *   variables: {
 *     id: // value for 'id'
 *     subjectId: // value for 'subjectId'
 *     userId: // value for 'userId'
 *   },
 * });
 */
export function useScheduleTeacherLinkMutation(
  options:
    | VueApolloComposable.UseMutationOptions<
        ScheduleTeacherLinkMutation,
        ScheduleTeacherLinkMutationVariables
      >
    | ReactiveFunction<
        VueApolloComposable.UseMutationOptions<
          ScheduleTeacherLinkMutation,
          ScheduleTeacherLinkMutationVariables
        >
      > = {},
) {
  return VueApolloComposable.useMutation<
    ScheduleTeacherLinkMutation,
    ScheduleTeacherLinkMutationVariables
  >(ScheduleTeacherLinkDocument, options)
}
export type ScheduleTeacherLinkMutationCompositionFunctionResult =
  VueApolloComposable.UseMutationReturn<
    ScheduleTeacherLinkMutation,
    ScheduleTeacherLinkMutationVariables
  >
