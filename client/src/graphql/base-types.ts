export type Maybe<T> = T | null
export type InputMaybe<T> = Maybe<T>
/** All built-in and custom scalars, mapped to their actual values */
export type Scalars = {
  ID: { input: string; output: string }
  String: { input: string; output: string }
  Boolean: { input: boolean; output: boolean }
  Int: { input: number; output: number }
  Float: { input: number; output: number }
  /** Date (isoformat) */
  Date: { input: string; output: string }
  /** Date with time (isoformat) */
  DateTime: { input: string; output: string }
  /** Represents a file upload. */
  Upload: { input: File; output: File }
  /** Represents NULL values */
  Void: { input: null; output: null }
}

export type AddChatParticipant = {
  __typename?: "AddChatParticipant"
  chatId: Scalars["Int"]["output"]
  participant: ChatParticipant
}

export type AdminStats = {
  __typename?: "AdminStats"
  attachments: AttachmentsStats
  chats: ChatsStats
  messages: MessagesStats
  messagesByDay: Array<DayCount>
  topChats: Array<ChatActivity>
  users: UsersStats
}

export type Attachment = IBaseType & {
  __typename?: "Attachment"
  contentType: Scalars["String"]["output"]
  createdAt: Scalars["DateTime"]["output"]
  downloadUrl: Scalars["String"]["output"]
  durationMs?: Maybe<Scalars["Int"]["output"]>
  height?: Maybe<Scalars["Int"]["output"]>
  id: Scalars["Int"]["output"]
  kind: EAttachmentKind
  name: Scalars["String"]["output"]
  size: Scalars["Int"]["output"]
  thumbnailUrl?: Maybe<Scalars["String"]["output"]>
  updatedAt: Scalars["DateTime"]["output"]
  url: Scalars["String"]["output"]
  width?: Maybe<Scalars["Int"]["output"]>
}

export type AttachmentUpload = {
  __typename?: "AttachmentUpload"
  attachment: Attachment
  thumbnailUploadUrl?: Maybe<Scalars["String"]["output"]>
  uploadUrl: Scalars["String"]["output"]
}

export type AttachmentUploadIn = {
  chatId: Scalars["Int"]["input"]
  contentType: Scalars["String"]["input"]
  durationMs?: InputMaybe<Scalars["Int"]["input"]>
  height?: InputMaybe<Scalars["Int"]["input"]>
  name: Scalars["String"]["input"]
  size: Scalars["Int"]["input"]
  width?: InputMaybe<Scalars["Int"]["input"]>
}

export type AttachmentUploadInvalidInputErrorObjectNotFoundError =
  AttachmentUpload | InvalidInputError | ObjectNotFoundError

export type AttachmentsStats = {
  __typename?: "AttachmentsStats"
  count: Scalars["Int"]["output"]
  totalSize: Scalars["Float"]["output"]
}

export type BasePaginationIn = {
  limit?: InputMaybe<Scalars["Int"]["input"]>
  offset?: InputMaybe<Scalars["Int"]["input"]>
}

export type CalendarLesson = {
  __typename?: "CalendarLesson"
  day: Scalars["Date"]["output"]
  end: Scalars["String"]["output"]
  first: Scalars["Int"]["output"]
  format: Scalars["String"]["output"]
  groups: Array<Scalars["String"]["output"]>
  id: Scalars["Int"]["output"]
  kind: Scalars["String"]["output"]
  last: Scalars["Int"]["output"]
  room: Scalars["String"]["output"]
  start: Scalars["String"]["output"]
  subgroup: Scalars["String"]["output"]
  subject: Scalars["String"]["output"]
  teacher: Scalars["String"]["output"]
}

export type Chat = IBaseType & {
  __typename?: "Chat"
  avatarUrl?: Maybe<Scalars["String"]["output"]>
  createdAt: Scalars["DateTime"]["output"]
  id: Scalars["Int"]["output"]
  lastMessage?: Maybe<Message>
  participants: Array<ChatParticipant>
  title: Scalars["String"]["output"]
  type: EChatType
  universityGroup?: Maybe<UniversityGroup>
  updatedAt: Scalars["DateTime"]["output"]
}

export type ChatActivity = {
  __typename?: "ChatActivity"
  chatId: Scalars["Int"]["output"]
  messages: Scalars["Int"]["output"]
  title: Scalars["String"]["output"]
  type: EChatType
  universityGroupTitle?: Maybe<Scalars["String"]["output"]>
}

export type ChatFiltersIn = {
  searchQuery?: InputMaybe<Scalars["String"]["input"]>
  type?: InputMaybe<EChatType>
  types?: InputMaybe<Array<EChatType>>
}

export type ChatHistoryMeta = IBaseMeta & {
  __typename?: "ChatHistoryMeta"
  count: Scalars["Int"]["output"]
  items: Array<HistoryItem>
}

export type ChatInvalidInputErrorObjectNotFoundError =
  Chat | InvalidInputError | ObjectNotFoundError

export type ChatInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError =
  Chat | InvalidInputError | ObjectAlreadyExistsError | ObjectNotFoundError

export type ChatParticipant = IBaseType &
  IChat &
  IUser & {
    __typename?: "ChatParticipant"
    chat: Chat
    createdAt: Scalars["DateTime"]["output"]
    id: Scalars["Int"]["output"]
    isAdmin: Scalars["Boolean"]["output"]
    isMuted: Scalars["Boolean"]["output"]
    lastReadAt?: Maybe<Scalars["DateTime"]["output"]>
    updatedAt: Scalars["DateTime"]["output"]
    user: User
  }

export type ChatParticipantIn = {
  chatId: Scalars["Int"]["input"]
  isAdmin: Scalars["Boolean"]["input"]
  isMuted: Scalars["Boolean"]["input"]
  userId: Scalars["Int"]["input"]
}

export type ChatParticipantObjectNotFoundError = ChatParticipant | ObjectNotFoundError

export type ChatParticipantObjectNotFoundErrorObjectAlreadyExistsErrorInvalidInputError =
  ChatParticipant | InvalidInputError | ObjectAlreadyExistsError | ObjectNotFoundError

export type ChatServiceMessage = {
  __typename?: "ChatServiceMessage"
  actor: Scalars["String"]["output"]
  amount?: Maybe<Scalars["Int"]["output"]>
  chatId: Scalars["Int"]["output"]
  createdAt: Scalars["DateTime"]["output"]
  fromPosition?: Maybe<Scalars["Int"]["output"]>
  id: Scalars["Int"]["output"]
  kind: EServiceKind
  messageId?: Maybe<Scalars["Int"]["output"]>
  previousTitle?: Maybe<Scalars["String"]["output"]>
  queueId?: Maybe<Scalars["Int"]["output"]>
  rollCallId?: Maybe<Scalars["Int"]["output"]>
  target?: Maybe<Scalars["String"]["output"]>
  targetId?: Maybe<Scalars["Int"]["output"]>
  title?: Maybe<Scalars["String"]["output"]>
  toPosition?: Maybe<Scalars["Int"]["output"]>
}

export type ChatUpdateIn = {
  title: Scalars["String"]["input"]
}

export type ChatsMeta = IBaseMeta & {
  __typename?: "ChatsMeta"
  chats: Array<Chat>
  count: Scalars["Int"]["output"]
}

export type ChatsMetaUnauthorizedError = ChatsMeta | UnauthorizedError

export type ChatsStats = {
  __typename?: "ChatsStats"
  private: Scalars["Int"]["output"]
  public: Scalars["Int"]["output"]
  university: Scalars["Int"]["output"]
}

export type CreateMessage = {
  __typename?: "CreateMessage"
  message: Message
}

export type CreateQueue = {
  __typename?: "CreateQueue"
  queue: Queue
}

export type CreatedUser = {
  __typename?: "CreatedUser"
  password: Scalars["String"]["output"]
  user: User
}

export type CreatedUserObjectAlreadyExistsErrorObjectNotFoundErrorInvalidInputError =
  CreatedUser | InvalidInputError | ObjectAlreadyExistsError | ObjectNotFoundError

export type CreatedUserObjectNotFoundError = CreatedUser | ObjectNotFoundError

export type DayCount = {
  __typename?: "DayCount"
  count: Scalars["Int"]["output"]
  date: Scalars["Date"]["output"]
}

export type DeleteMessage = {
  __typename?: "DeleteMessage"
  message: Message
}

export type DeleteQueue = {
  __typename?: "DeleteQueue"
  queue: Queue
}

export enum EAttachmentKind {
  File = "FILE",
  Image = "IMAGE",
  Video = "VIDEO",
}

export enum EChatType {
  Private = "PRIVATE",
  Public = "PUBLIC",
  University = "UNIVERSITY",
}

export enum EServiceKind {
  AccountDeleted = "ACCOUNT_DELETED",
  AdminGranted = "ADMIN_GRANTED",
  AdminRevoked = "ADMIN_REVOKED",
  AdminTransferred = "ADMIN_TRANSFERRED",
  AvatarChanged = "AVATAR_CHANGED",
  AvatarDeleted = "AVATAR_DELETED",
  ChatCreated = "CHAT_CREATED",
  ChatRenamed = "CHAT_RENAMED",
  GroupRenamed = "GROUP_RENAMED",
  HeadGranted = "HEAD_GRANTED",
  HeadRevoked = "HEAD_REVOKED",
  MembersImported = "MEMBERS_IMPORTED",
  MemberAdded = "MEMBER_ADDED",
  MemberLeft = "MEMBER_LEFT",
  MemberRemoved = "MEMBER_REMOVED",
  Muted = "MUTED",
  Pin = "PIN",
  QueueCreated = "QUEUE_CREATED",
  QueueDeleted = "QUEUE_DELETED",
  QueueJoined = "QUEUE_JOINED",
  QueueLeft = "QUEUE_LEFT",
  QueueMoved = "QUEUE_MOVED",
  QueueRenamed = "QUEUE_RENAMED",
  RollCallMarked = "ROLL_CALL_MARKED",
  RollCallUnmarked = "ROLL_CALL_UNMARKED",
  StudentAdded = "STUDENT_ADDED",
  StudentRemoved = "STUDENT_REMOVED",
  Unmuted = "UNMUTED",
  Unpin = "UNPIN",
}

export enum EUserRole {
  Student = "STUDENT",
  Teacher = "TEACHER",
}

export type Event =
  | AddChatParticipant
  | ChatServiceMessage
  | CreateMessage
  | CreateQueue
  | DeleteMessage
  | DeleteQueue
  | RemoveChatParticipant
  | UpdateMessage
  | UpdateQueue
  | UpdateRollCall

export type GroupCorrection = {
  fileId: Scalars["Int"]["input"]
  group: Scalars["String"]["input"]
}

export type GroupReview = {
  __typename?: "GroupReview"
  added: Scalars["Int"]["output"]
  changed: Scalars["Int"]["output"]
  conflicts: Array<Scalars["String"]["output"]>
  differences: Array<Scalars["String"]["output"]>
  errors: Array<Scalars["String"]["output"]>
  fileId: Scalars["Int"]["output"]
  filename: Scalars["String"]["output"]
  group: Scalars["String"]["output"]
  groupId?: Maybe<Scalars["Int"]["output"]>
  records: Array<ScheduleRecord>
  removed: Scalars["Int"]["output"]
  total: Scalars["Int"]["output"]
  version: Scalars["Int"]["output"]
  warnings: Array<Scalars["String"]["output"]>
}

export type HistoryItem = ChatServiceMessage | Message

export type IAppError = {
  message: Scalars["String"]["output"]
}

export type IBaseMeta = {
  count: Scalars["Int"]["output"]
}

export type IBaseType = {
  createdAt: Scalars["DateTime"]["output"]
  id: Scalars["Int"]["output"]
  updatedAt: Scalars["DateTime"]["output"]
}

export type IChat = {
  chat: Chat
}

export type IMessage = {
  message: Message
}

export type IUser = {
  user: User
}

export type ImportReport = {
  __typename?: "ImportReport"
  createdLessons: Scalars["Int"]["output"]
  deletedLessons: Scalars["Int"]["output"]
  files: Array<GroupReview>
  id: Scalars["Int"]["output"]
  newGroups: Array<Scalars["String"]["output"]>
  newSubjects: Array<Scalars["String"]["output"]>
  revision: Scalars["Int"]["output"]
  teachers: Array<TeacherMatch>
}

export type InvalidInputError = IAppError & {
  __typename?: "InvalidInputError"
  message: Scalars["String"]["output"]
}

export type JwTs = {
  __typename?: "JWTs"
  accessToken: Scalars["String"]["output"]
  refreshToken: Scalars["String"]["output"]
}

export type JwTsObjectNotFoundErrorUnauthorizedErrorTooManyRequestsError =
  JwTs | ObjectNotFoundError | TooManyRequestsError | UnauthorizedError

export type JwTsUnauthorizedErrorObjectNotFoundError =
  JwTs | ObjectNotFoundError | UnauthorizedError

export type Message = IBaseType &
  IChat &
  IUser & {
    __typename?: "Message"
    attachments: Array<Attachment>
    chat: Chat
    createdAt: Scalars["DateTime"]["output"]
    id: Scalars["Int"]["output"]
    pinnedAt?: Maybe<Scalars["DateTime"]["output"]>
    replyTo?: Maybe<Message>
    rollCall?: Maybe<RollCall>
    text: Scalars["String"]["output"]
    updatedAt: Scalars["DateTime"]["output"]
    user: User
  }

export type MessageFiltersIn = {
  chatId: Scalars["Int"]["input"]
  pinnedOnly?: Scalars["Boolean"]["input"]
}

export type MessageIn = {
  attachmentIds?: Array<Scalars["Int"]["input"]>
  chatId: Scalars["Int"]["input"]
  mentionedUserIds: Array<Scalars["Int"]["input"]>
  replyToMessageId?: InputMaybe<Scalars["Int"]["input"]>
  rollCallDeadline?: InputMaybe<Scalars["DateTime"]["input"]>
  text: Scalars["String"]["input"]
}

export type MessageInvalidInputErrorObjectNotFoundError =
  InvalidInputError | Message | ObjectNotFoundError

export type MessageObjectNotFoundError = Message | ObjectNotFoundError

export type MessageUpdateIn = {
  mentionedUserIds: Array<Scalars["Int"]["input"]>
  text: Scalars["String"]["input"]
}

export type MessagesMeta = IBaseMeta & {
  __typename?: "MessagesMeta"
  count: Scalars["Int"]["output"]
  messages: Array<Message>
}

export type MessagesStats = {
  __typename?: "MessagesStats"
  activeUsersWeek: Scalars["Int"]["output"]
  today: Scalars["Int"]["output"]
  total: Scalars["Int"]["output"]
  week: Scalars["Int"]["output"]
}

export type Mutation = {
  __typename?: "Mutation"
  addParticipantToChat: ChatParticipantObjectNotFoundErrorObjectAlreadyExistsErrorInvalidInputError
  chatAvatarDelete: ChatInvalidInputErrorObjectNotFoundError
  chatAvatarUpdate: ChatInvalidInputErrorObjectNotFoundError
  createAttachmentUpload: AttachmentUploadInvalidInputErrorObjectNotFoundError
  createMessage: MessageInvalidInputErrorObjectNotFoundError
  createPrivateChat: ChatInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError
  createPublicChat: ChatInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError
  createQueue: QueueInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError
  createUniversityChat: ChatInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError
  deleteChat: ChatInvalidInputErrorObjectNotFoundError
  deleteMessage: MessageObjectNotFoundError
  deleteQueue: QueueInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError
  hideNotification?: Maybe<ObjectNotFoundError>
  joinQueue: QueueInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError
  leaveChat: ChatInvalidInputErrorObjectNotFoundError
  leaveQueue: QueueInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError
  login: JwTsObjectNotFoundErrorUnauthorizedErrorTooManyRequestsError
  logout?: Maybe<Scalars["Void"]["output"]>
  markChatRead: ChatParticipantObjectNotFoundError
  markRollCall: RollCallInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError
  moveQueueMember: QueueInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError
  pinMessage: Message
  refresh: JwTsUnauthorizedErrorObjectNotFoundError
  removeParticipantFromChat?: Maybe<Scalars["Void"]["output"]>
  scheduleImportCancel: Scalars["Boolean"]["output"]
  scheduleImportConfirm: ImportReport
  scheduleImportPreview: ImportReport
  scheduleImportReview: ImportReport
  scheduleTeacherLink: Scalars["Boolean"]["output"]
  studentGroupUpdate: UserObjectAlreadyExistsErrorObjectNotFoundErrorInvalidInputError
  unmarkRollCall: RollCallInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError
  unpinMessage: Message
  updateChat: ChatInvalidInputErrorObjectNotFoundError
  updateChatParticipantPermissions: ChatParticipantObjectNotFoundError
  updateMessage: MessageObjectNotFoundError
  updateQueue: QueueInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError
  updateUniversityGroup: UniversityGroupObjectNotFoundErrorObjectAlreadyExistsError
  userAvatarDelete: User
  userAvatarUpdate: UserInvalidInputError
  userBlock: UserObjectNotFoundErrorInvalidInputError
  userCreate: CreatedUserObjectAlreadyExistsErrorObjectNotFoundErrorInvalidInputError
  userDelete?: Maybe<Scalars["Void"]["output"]>
  userResetPassword: CreatedUserObjectNotFoundError
  userResetPasswordConfirm?: Maybe<ObjectNotFoundErrorTooManyRequestsError>
  userResetPasswordRequest?: Maybe<TooManyRequestsError>
  userUnblock: UserObjectNotFoundErrorInvalidInputError
  userUpdate: UserObjectAlreadyExistsErrorObjectNotFoundErrorInvalidInputError
  usersImport: UsersImportReportInvalidInputError
}

export type MutationAddParticipantToChatArgs = {
  input: ChatParticipantIn
}

export type MutationChatAvatarDeleteArgs = {
  chatId: Scalars["Int"]["input"]
}

export type MutationChatAvatarUpdateArgs = {
  chatId: Scalars["Int"]["input"]
  file: Scalars["Upload"]["input"]
}

export type MutationCreateAttachmentUploadArgs = {
  input: AttachmentUploadIn
}

export type MutationCreateMessageArgs = {
  input: MessageIn
}

export type MutationCreatePrivateChatArgs = {
  input: PrivateChatIn
}

export type MutationCreatePublicChatArgs = {
  input: PublicChatIn
}

export type MutationCreateQueueArgs = {
  title: Scalars["String"]["input"]
  universityGroupId: Scalars["Int"]["input"]
}

export type MutationCreateUniversityChatArgs = {
  input: UniversityChatIn
}

export type MutationDeleteChatArgs = {
  chatId: Scalars["Int"]["input"]
}

export type MutationDeleteMessageArgs = {
  messageId: Scalars["Int"]["input"]
}

export type MutationDeleteQueueArgs = {
  queueId: Scalars["Int"]["input"]
}

export type MutationHideNotificationArgs = {
  id: Scalars["Int"]["input"]
}

export type MutationJoinQueueArgs = {
  queueId: Scalars["Int"]["input"]
}

export type MutationLeaveChatArgs = {
  chatId: Scalars["Int"]["input"]
}

export type MutationLeaveQueueArgs = {
  queueId: Scalars["Int"]["input"]
}

export type MutationLoginArgs = {
  input: UserCredentialsIn
}

export type MutationMarkChatReadArgs = {
  chatId: Scalars["Int"]["input"]
}

export type MutationMarkRollCallArgs = {
  rollCallId: Scalars["Int"]["input"]
}

export type MutationMoveQueueMemberArgs = {
  position: Scalars["Int"]["input"]
  queueId: Scalars["Int"]["input"]
  userId: Scalars["Int"]["input"]
}

export type MutationPinMessageArgs = {
  messageId: Scalars["Int"]["input"]
}

export type MutationRemoveParticipantFromChatArgs = {
  chatId: Scalars["Int"]["input"]
  userId: Scalars["Int"]["input"]
}

export type MutationScheduleImportCancelArgs = {
  id: Scalars["Int"]["input"]
  revision: Scalars["Int"]["input"]
}

export type MutationScheduleImportConfirmArgs = {
  acceptConflicts: Scalars["Boolean"]["input"]
  approveCreation: Scalars["Boolean"]["input"]
  approveRemoval: Scalars["Boolean"]["input"]
  id: Scalars["Int"]["input"]
  revision: Scalars["Int"]["input"]
}

export type MutationScheduleImportPreviewArgs = {
  files: Array<Scalars["Upload"]["input"]>
  term: ScheduleTerm
  year: Scalars["Int"]["input"]
}

export type MutationScheduleImportReviewArgs = {
  edits: Array<RecordCorrection>
  groups: Array<GroupCorrection>
  id: Scalars["Int"]["input"]
  revision: Scalars["Int"]["input"]
  teachers: Array<TeacherChoice>
}

export type MutationScheduleTeacherLinkArgs = {
  id: Scalars["Int"]["input"]
  subjectId: Scalars["Int"]["input"]
  userId?: InputMaybe<Scalars["Int"]["input"]>
}

export type MutationStudentGroupUpdateArgs = {
  groupId?: InputMaybe<Scalars["Int"]["input"]>
  userId: Scalars["Int"]["input"]
}

export type MutationUnmarkRollCallArgs = {
  rollCallId: Scalars["Int"]["input"]
}

export type MutationUnpinMessageArgs = {
  messageId: Scalars["Int"]["input"]
}

export type MutationUpdateChatArgs = {
  chatId: Scalars["Int"]["input"]
  input: ChatUpdateIn
}

export type MutationUpdateChatParticipantPermissionsArgs = {
  input: ChatParticipantIn
}

export type MutationUpdateMessageArgs = {
  input: MessageUpdateIn
  messageId: Scalars["Int"]["input"]
}

export type MutationUpdateQueueArgs = {
  queueId: Scalars["Int"]["input"]
  title: Scalars["String"]["input"]
}

export type MutationUpdateUniversityGroupArgs = {
  id: Scalars["Int"]["input"]
  title: Scalars["String"]["input"]
}

export type MutationUserAvatarUpdateArgs = {
  file: Scalars["Upload"]["input"]
}

export type MutationUserBlockArgs = {
  id: Scalars["Int"]["input"]
}

export type MutationUserCreateArgs = {
  input: UserIn
}

export type MutationUserDeleteArgs = {
  id: Scalars["Int"]["input"]
}

export type MutationUserResetPasswordArgs = {
  id: Scalars["Int"]["input"]
}

export type MutationUserResetPasswordConfirmArgs = {
  code: Scalars["String"]["input"]
  id: Scalars["Int"]["input"]
}

export type MutationUserResetPasswordRequestArgs = {
  email: Scalars["String"]["input"]
}

export type MutationUserUnblockArgs = {
  id: Scalars["Int"]["input"]
}

export type MutationUserUpdateArgs = {
  id: Scalars["Int"]["input"]
  input: UserIn
}

export type MutationUsersImportArgs = {
  file: Scalars["Upload"]["input"]
}

export type Notification = IBaseType &
  IMessage & {
    __typename?: "Notification"
    createdAt: Scalars["DateTime"]["output"]
    id: Scalars["Int"]["output"]
    isHidden: Scalars["Boolean"]["output"]
    message: Message
    updatedAt: Scalars["DateTime"]["output"]
  }

export type NotificationsMeta = IBaseMeta & {
  __typename?: "NotificationsMeta"
  count: Scalars["Int"]["output"]
  notifications: Array<Notification>
}

export type ObjectAlreadyExistsError = IAppError & {
  __typename?: "ObjectAlreadyExistsError"
  message: Scalars["String"]["output"]
}

export type ObjectNotFoundError = IAppError & {
  __typename?: "ObjectNotFoundError"
  message: Scalars["String"]["output"]
}

export type ObjectNotFoundErrorTooManyRequestsError = ObjectNotFoundError | TooManyRequestsError

export type PersonalSchedule = {
  __typename?: "PersonalSchedule"
  available: Scalars["Boolean"]["output"]
  lessons: Array<CalendarLesson>
}

export type PrivateChatIn = {
  participantId: Scalars["Int"]["input"]
}

export type PublicChatIn = {
  participantIds?: InputMaybe<Array<Scalars["Int"]["input"]>>
  title: Scalars["String"]["input"]
}

export type Query = {
  __typename?: "Query"
  adminGroupSchedule: PersonalSchedule
  adminStats: AdminStats
  chatHistory: ChatHistoryMeta
  chats: ChatsMeta
  health: Scalars["Int"]["output"]
  me: UserObjectNotFoundError
  meChats: ChatsMetaUnauthorizedError
  meNotifications: NotificationsMeta
  messagePosition: Scalars["Int"]["output"]
  messages: MessagesMeta
  mySchedule: PersonalSchedule
  queues: Array<Queue>
  scheduleLimits: ScheduleLimits
  scheduleSubjects: Array<Scalars["String"]["output"]>
  scheduleTeacherAccounts: Array<TeacherAccount>
  scheduleTeachers: Array<TeacherMatch>
  scheduledGroupIds: Array<Scalars["Int"]["output"]>
  universityGroups: Array<UniversityGroup>
  users: UsersMeta
  usersImportTemplate: XlsxFile
}

export type QueryAdminGroupScheduleArgs = {
  end: Scalars["Date"]["input"]
  groupId: Scalars["Int"]["input"]
  start: Scalars["Date"]["input"]
}

export type QueryAdminStatsArgs = {
  days?: Scalars["Int"]["input"]
  timezone?: Scalars["String"]["input"]
}

export type QueryChatHistoryArgs = {
  chatId: Scalars["Int"]["input"]
  pagination?: InputMaybe<BasePaginationIn>
}

export type QueryChatsArgs = {
  filters?: InputMaybe<ChatFiltersIn>
  pagination?: InputMaybe<BasePaginationIn>
}

export type QueryMeChatsArgs = {
  filters?: InputMaybe<ChatFiltersIn>
  pagination?: InputMaybe<BasePaginationIn>
}

export type QueryMeNotificationsArgs = {
  pagination?: InputMaybe<BasePaginationIn>
}

export type QueryMessagePositionArgs = {
  includeServiceMessages?: Scalars["Boolean"]["input"]
  messageId: Scalars["Int"]["input"]
}

export type QueryMessagesArgs = {
  filters: MessageFiltersIn
  pagination?: InputMaybe<BasePaginationIn>
}

export type QueryMyScheduleArgs = {
  end: Scalars["Date"]["input"]
  start: Scalars["Date"]["input"]
}

export type QueryQueuesArgs = {
  universityGroupId: Scalars["Int"]["input"]
}

export type QueryScheduleSubjectsArgs = {
  searchQuery?: InputMaybe<Scalars["String"]["input"]>
}

export type QueryScheduleTeachersArgs = {
  onlyWithoutAccount?: Scalars["Boolean"]["input"]
  searchQuery?: InputMaybe<Scalars["String"]["input"]>
}

export type QueryScheduledGroupIdsArgs = {
  term: ScheduleTerm
  year: Scalars["Int"]["input"]
}

export type QueryUsersArgs = {
  filters?: InputMaybe<UserFiltersIn>
  pagination?: InputMaybe<BasePaginationIn>
}

export type Queue = IBaseType & {
  __typename?: "Queue"
  createdAt: Scalars["DateTime"]["output"]
  id: Scalars["Int"]["output"]
  members: Array<QueueMember>
  title: Scalars["String"]["output"]
  universityGroupId: Scalars["Int"]["output"]
  updatedAt: Scalars["DateTime"]["output"]
}

export type QueueInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError =
  InvalidInputError | ObjectAlreadyExistsError | ObjectNotFoundError | Queue

export type QueueMember = IBaseType &
  IUser & {
    __typename?: "QueueMember"
    createdAt: Scalars["DateTime"]["output"]
    id: Scalars["Int"]["output"]
    position: Scalars["Int"]["output"]
    updatedAt: Scalars["DateTime"]["output"]
    user: User
  }

export type RecordCorrection = {
  fileId: Scalars["Int"]["input"]
  first: Scalars["Int"]["input"]
  index: Scalars["Int"]["input"]
  kind: Scalars["String"]["input"]
  last: Scalars["Int"]["input"]
  room: Scalars["String"]["input"]
  rule: Scalars["String"]["input"]
  subgroup: Scalars["String"]["input"]
  subject: Scalars["String"]["input"]
  teacher: Scalars["String"]["input"]
}

export type RemoveChatParticipant = {
  __typename?: "RemoveChatParticipant"
  chatId: Scalars["Int"]["output"]
  participant: ChatParticipant
  userId: Scalars["Int"]["output"]
}

export type RollCall = IBaseType & {
  __typename?: "RollCall"
  chatId: Scalars["Int"]["output"]
  createdAt: Scalars["DateTime"]["output"]
  deadline: Scalars["DateTime"]["output"]
  id: Scalars["Int"]["output"]
  marks: Array<RollCallMark>
  messageId: Scalars["Int"]["output"]
  updatedAt: Scalars["DateTime"]["output"]
}

export type RollCallInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError =
  InvalidInputError | ObjectAlreadyExistsError | ObjectNotFoundError | RollCall

export type RollCallMark = IBaseType &
  IUser & {
    __typename?: "RollCallMark"
    createdAt: Scalars["DateTime"]["output"]
    id: Scalars["Int"]["output"]
    updatedAt: Scalars["DateTime"]["output"]
    user: User
  }

export type ScheduleLimits = {
  __typename?: "ScheduleLimits"
  maxFileSize: Scalars["Int"]["output"]
  maxFiles: Scalars["Int"]["output"]
}

export type ScheduleRecord = {
  __typename?: "ScheduleRecord"
  day: Scalars["Int"]["output"]
  error: Scalars["String"]["output"]
  first: Scalars["Int"]["output"]
  kind: Scalars["String"]["output"]
  last: Scalars["Int"]["output"]
  raw: Scalars["String"]["output"]
  room: Scalars["String"]["output"]
  rule: Scalars["String"]["output"]
  subgroup: Scalars["String"]["output"]
  subject: Scalars["String"]["output"]
  teacher: Scalars["String"]["output"]
}

export enum ScheduleTerm {
  Autumn = "AUTUMN",
  Spring = "SPRING",
}

export type Subscription = {
  __typename?: "Subscription"
  events: Event
}

export type SubscriptionEventsArgs = {
  includeServiceMessages?: Scalars["Boolean"]["input"]
}

export type TeacherAccount = {
  __typename?: "TeacherAccount"
  email: Scalars["String"]["output"]
  id: Scalars["Int"]["output"]
  name: Scalars["String"]["output"]
}

export type TeacherChoice = {
  name: Scalars["String"]["input"]
  subject: Scalars["String"]["input"]
  userId?: InputMaybe<Scalars["Int"]["input"]>
}

export type TeacherMatch = {
  __typename?: "TeacherMatch"
  candidates: Array<Scalars["Int"]["output"]>
  id?: Maybe<Scalars["Int"]["output"]>
  isNew: Scalars["Boolean"]["output"]
  name: Scalars["String"]["output"]
  previousUserId?: Maybe<Scalars["Int"]["output"]>
  subject: Scalars["String"]["output"]
  subjectId?: Maybe<Scalars["Int"]["output"]>
  userId?: Maybe<Scalars["Int"]["output"]>
}

export type TooManyRequestsError = IAppError & {
  __typename?: "TooManyRequestsError"
  message: Scalars["String"]["output"]
}

export type UnauthorizedError = IAppError & {
  __typename?: "UnauthorizedError"
  message: Scalars["String"]["output"]
}

export type UniversityChatIn = {
  title: Scalars["String"]["input"]
  universityGroupTitle: Scalars["String"]["input"]
}

export type UniversityGroup = IBaseType & {
  __typename?: "UniversityGroup"
  createdAt: Scalars["DateTime"]["output"]
  id: Scalars["Int"]["output"]
  title: Scalars["String"]["output"]
  updatedAt: Scalars["DateTime"]["output"]
}

export type UniversityGroupObjectNotFoundErrorObjectAlreadyExistsError =
  ObjectAlreadyExistsError | ObjectNotFoundError | UniversityGroup

export type UpdateMessage = {
  __typename?: "UpdateMessage"
  message: Message
}

export type UpdateQueue = {
  __typename?: "UpdateQueue"
  queue: Queue
}

export type UpdateRollCall = {
  __typename?: "UpdateRollCall"
  rollCall: RollCall
}

export type User = IBaseType & {
  __typename?: "User"
  avatarUrl: Scalars["String"]["output"]
  createdAt: Scalars["DateTime"]["output"]
  email: Scalars["String"]["output"]
  fullName: Scalars["String"]["output"]
  id: Scalars["Int"]["output"]
  isAdmin: Scalars["Boolean"]["output"]
  isBlocked: Scalars["Boolean"]["output"]
  isOnline: Scalars["Boolean"]["output"]
  lastOnlineAt?: Maybe<Scalars["DateTime"]["output"]>
  name: Scalars["String"]["output"]
  patronymic?: Maybe<Scalars["String"]["output"]>
  role: EUserRole
  surname: Scalars["String"]["output"]
  universityGroup?: Maybe<UniversityGroup>
  updatedAt: Scalars["DateTime"]["output"]
}

export type UserCredentialsIn = {
  email: Scalars["String"]["input"]
  password: Scalars["String"]["input"]
}

export type UserFiltersIn = {
  isAdmin?: InputMaybe<Scalars["Boolean"]["input"]>
  isBlocked?: InputMaybe<Scalars["Boolean"]["input"]>
  role?: InputMaybe<EUserRole>
  searchQuery?: InputMaybe<Scalars["String"]["input"]>
  universityGroupId?: InputMaybe<Scalars["Int"]["input"]>
}

export type UserIn = {
  email: Scalars["String"]["input"]
  isAdmin: Scalars["Boolean"]["input"]
  name: Scalars["String"]["input"]
  patronymic?: InputMaybe<Scalars["String"]["input"]>
  role: EUserRole
  surname: Scalars["String"]["input"]
  universityGroupId?: InputMaybe<Scalars["Int"]["input"]>
}

export type UserInvalidInputError = InvalidInputError | User

export type UserObjectAlreadyExistsErrorObjectNotFoundErrorInvalidInputError =
  InvalidInputError | ObjectAlreadyExistsError | ObjectNotFoundError | User

export type UserObjectNotFoundError = ObjectNotFoundError | User

export type UserObjectNotFoundErrorInvalidInputError =
  InvalidInputError | ObjectNotFoundError | User

export type UsersImportReport = {
  __typename?: "UsersImportReport"
  failed: Scalars["Int"]["output"]
  file: XlsxFile
  succeeded: Scalars["Int"]["output"]
  total: Scalars["Int"]["output"]
}

export type UsersImportReportInvalidInputError = InvalidInputError | UsersImportReport

export type UsersMeta = IBaseMeta & {
  __typename?: "UsersMeta"
  count: Scalars["Int"]["output"]
  users: Array<User>
}

export type UsersStats = {
  __typename?: "UsersStats"
  blocked: Scalars["Int"]["output"]
  online: Scalars["Int"]["output"]
  students: Scalars["Int"]["output"]
  teachers: Scalars["Int"]["output"]
  total: Scalars["Int"]["output"]
  withoutGroup: Scalars["Int"]["output"]
}

export type XlsxFile = {
  __typename?: "XlsxFile"
  content: Scalars["String"]["output"]
  filename: Scalars["String"]["output"]
}
