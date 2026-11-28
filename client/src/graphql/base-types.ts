export type Maybe<T> = T | null
export type InputMaybe<T> = Maybe<T>
/** All built-in and custom scalars, mapped to their actual values */
export type Scalars = {
  ID: { input: string; output: string }
  String: { input: string; output: string }
  Boolean: { input: boolean; output: boolean }
  Int: { input: number; output: number }
  Float: { input: number; output: number }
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

export type BasePaginationIn = {
  limit?: InputMaybe<Scalars["Int"]["input"]>
  offset?: InputMaybe<Scalars["Int"]["input"]>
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
  updatedAt: Scalars["DateTime"]["output"]
}

export type ChatFiltersIn = {
  searchQuery?: InputMaybe<Scalars["String"]["input"]>
  type?: InputMaybe<EChatType>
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

export type ChatUpdateIn = {
  title: Scalars["String"]["input"]
}

export type ChatsMeta = IBaseMeta & {
  __typename?: "ChatsMeta"
  chats: Array<Chat>
  count: Scalars["Int"]["output"]
}

export type ChatsMetaUnauthorizedError = ChatsMeta | UnauthorizedError

export type CreateMessage = {
  __typename?: "CreateMessage"
  message: Message
}

export type CreatedUser = {
  __typename?: "CreatedUser"
  password: Scalars["String"]["output"]
  user: User
}

export type CreatedUserObjectAlreadyExistsError = CreatedUser | ObjectAlreadyExistsError

export type DeleteMessage = {
  __typename?: "DeleteMessage"
  message: Message
}

export enum EAttachmentKind {
  File = "FILE",
  Image = "IMAGE",
  Video = "VIDEO",
}

export enum EChatType {
  Private = "PRIVATE",
  Public = "PUBLIC",
}

export enum EUserRole {
  Student = "STUDENT",
  Teacher = "TEACHER",
}

export type Event =
  AddChatParticipant | CreateMessage | DeleteMessage | RemoveChatParticipant | UpdateMessage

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

export type InvalidInputError = IAppError & {
  __typename?: "InvalidInputError"
  message: Scalars["String"]["output"]
}

export type JwTs = {
  __typename?: "JWTs"
  accessToken: Scalars["String"]["output"]
  refreshToken: Scalars["String"]["output"]
}

export type JwTsObjectNotFoundErrorTooManyRequestsError =
  JwTs | ObjectNotFoundError | TooManyRequestsError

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
    replyTo?: Maybe<Message>
    text: Scalars["String"]["output"]
    updatedAt: Scalars["DateTime"]["output"]
    user: User
  }

export type MessageFiltersIn = {
  chatId: Scalars["Int"]["input"]
}

export type MessageIn = {
  attachmentIds?: Array<Scalars["Int"]["input"]>
  chatId: Scalars["Int"]["input"]
  mentionedUserIds: Array<Scalars["Int"]["input"]>
  replyToMessageId?: InputMaybe<Scalars["Int"]["input"]>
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

export type Mutation = {
  __typename?: "Mutation"
  addParticipantToChat: ChatParticipantObjectNotFoundErrorObjectAlreadyExistsErrorInvalidInputError
  chatAvatarDelete: ChatInvalidInputErrorObjectNotFoundError
  chatAvatarUpdate: ChatInvalidInputErrorObjectNotFoundError
  createAttachmentUpload: AttachmentUploadInvalidInputErrorObjectNotFoundError
  createMessage: MessageInvalidInputErrorObjectNotFoundError
  createPrivateChat: ChatInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError
  createPublicChat: ChatInvalidInputErrorObjectNotFoundErrorObjectAlreadyExistsError
  createSystemNotification: SystemNotification
  deleteChat: ChatInvalidInputErrorObjectNotFoundError
  deleteMessage: MessageObjectNotFoundError
  hideNotification?: Maybe<ObjectNotFoundError>
  leaveChat: ChatInvalidInputErrorObjectNotFoundError
  login: JwTsObjectNotFoundErrorTooManyRequestsError
  logout?: Maybe<Scalars["Void"]["output"]>
  markChatRead: ChatParticipantObjectNotFoundError
  markSystemNotificationRead?: Maybe<ObjectNotFoundError>
  refresh: JwTsUnauthorizedErrorObjectNotFoundError
  removeParticipantFromChat?: Maybe<Scalars["Void"]["output"]>
  updateChat: ChatInvalidInputErrorObjectNotFoundError
  updateChatParticipantPermissions: ChatParticipantObjectNotFoundError
  updateMessage: MessageObjectNotFoundError
  updateSystemNotification: SystemNotificationObjectNotFoundError
  userAvatarDelete: User
  userAvatarUpdate: UserInvalidInputError
  userCreate: CreatedUserObjectAlreadyExistsError
  userDelete?: Maybe<Scalars["Void"]["output"]>
  userResetPasswordConfirm?: Maybe<ObjectNotFoundErrorTooManyRequestsError>
  userResetPasswordRequest?: Maybe<TooManyRequestsError>
  userUpdate: UserObjectAlreadyExistsErrorObjectNotFoundError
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

export type MutationCreateSystemNotificationArgs = {
  input: SystemNotificationIn
}

export type MutationDeleteChatArgs = {
  chatId: Scalars["Int"]["input"]
}

export type MutationDeleteMessageArgs = {
  messageId: Scalars["Int"]["input"]
}

export type MutationHideNotificationArgs = {
  id: Scalars["Int"]["input"]
}

export type MutationLeaveChatArgs = {
  chatId: Scalars["Int"]["input"]
}

export type MutationLoginArgs = {
  input: UserCredentialsIn
}

export type MutationMarkChatReadArgs = {
  chatId: Scalars["Int"]["input"]
}

export type MutationMarkSystemNotificationReadArgs = {
  id: Scalars["Int"]["input"]
}

export type MutationRemoveParticipantFromChatArgs = {
  chatId: Scalars["Int"]["input"]
  userId: Scalars["Int"]["input"]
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

export type MutationUpdateSystemNotificationArgs = {
  id: Scalars["Int"]["input"]
  input: SystemNotificationIn
}

export type MutationUserAvatarUpdateArgs = {
  file: Scalars["Upload"]["input"]
}

export type MutationUserCreateArgs = {
  input: UserIn
}

export type MutationUserDeleteArgs = {
  id: Scalars["Int"]["input"]
}

export type MutationUserResetPasswordConfirmArgs = {
  code: Scalars["String"]["input"]
  id: Scalars["Int"]["input"]
}

export type MutationUserResetPasswordRequestArgs = {
  email: Scalars["String"]["input"]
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

export type PrivateChatIn = {
  participantId: Scalars["Int"]["input"]
}

export type PublicChatIn = {
  participantIds?: InputMaybe<Array<Scalars["Int"]["input"]>>
  title: Scalars["String"]["input"]
}

export type Query = {
  __typename?: "Query"
  chats: ChatsMeta
  health: Scalars["Int"]["output"]
  me: UserObjectNotFoundError
  meChats: ChatsMetaUnauthorizedError
  meNotifications: NotificationsMeta
  meSystemNotifications: SystemNotificationsMeta
  messagePosition: Scalars["Int"]["output"]
  messages: MessagesMeta
  systemNotifications: SystemNotificationsMeta
  users: UsersMeta
  usersImportTemplate: XlsxFile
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

export type QueryMeSystemNotificationsArgs = {
  filters?: InputMaybe<SystemNotificationFiltersIn>
  pagination?: InputMaybe<BasePaginationIn>
}

export type QueryMessagePositionArgs = {
  messageId: Scalars["Int"]["input"]
}

export type QueryMessagesArgs = {
  filters: MessageFiltersIn
  pagination?: InputMaybe<BasePaginationIn>
}

export type QuerySystemNotificationsArgs = {
  pagination?: InputMaybe<BasePaginationIn>
}

export type QueryUsersArgs = {
  filters?: InputMaybe<UserFiltersIn>
  pagination?: InputMaybe<BasePaginationIn>
}

export type RemoveChatParticipant = {
  __typename?: "RemoveChatParticipant"
  chatId: Scalars["Int"]["output"]
  participant: ChatParticipant
}

export type Subscription = {
  __typename?: "Subscription"
  events: Event
}

export type SystemNotification = IBaseType & {
  __typename?: "SystemNotification"
  createdAt: Scalars["DateTime"]["output"]
  expiresAt?: Maybe<Scalars["DateTime"]["output"]>
  id: Scalars["Int"]["output"]
  text: Scalars["String"]["output"]
  title: Scalars["String"]["output"]
  updatedAt: Scalars["DateTime"]["output"]
}

export type SystemNotificationFiltersIn = {
  onlyActive?: InputMaybe<Scalars["Boolean"]["input"]>
  onlyUnread?: InputMaybe<Scalars["Boolean"]["input"]>
}

export type SystemNotificationIn = {
  expiresAt?: InputMaybe<Scalars["DateTime"]["input"]>
  text: Scalars["String"]["input"]
  title: Scalars["String"]["input"]
}

export type SystemNotificationObjectNotFoundError = ObjectNotFoundError | SystemNotification

export type SystemNotificationsMeta = IBaseMeta & {
  __typename?: "SystemNotificationsMeta"
  count: Scalars["Int"]["output"]
  systemNotifications: Array<SystemNotification>
}

export type TooManyRequestsError = IAppError & {
  __typename?: "TooManyRequestsError"
  message: Scalars["String"]["output"]
}

export type UnauthorizedError = IAppError & {
  __typename?: "UnauthorizedError"
  message: Scalars["String"]["output"]
}

export type UpdateMessage = {
  __typename?: "UpdateMessage"
  message: Message
}

export type User = IBaseType & {
  __typename?: "User"
  avatarUrl: Scalars["String"]["output"]
  createdAt: Scalars["DateTime"]["output"]
  email: Scalars["String"]["output"]
  fullName: Scalars["String"]["output"]
  id: Scalars["Int"]["output"]
  isAdmin: Scalars["Boolean"]["output"]
  isOnline: Scalars["Boolean"]["output"]
  lastOnlineAt?: Maybe<Scalars["DateTime"]["output"]>
  name: Scalars["String"]["output"]
  patronymic?: Maybe<Scalars["String"]["output"]>
  role: EUserRole
  surname: Scalars["String"]["output"]
  updatedAt: Scalars["DateTime"]["output"]
}

export type UserCredentialsIn = {
  email: Scalars["String"]["input"]
  password: Scalars["String"]["input"]
}

export type UserFiltersIn = {
  isAdmin?: InputMaybe<Scalars["Boolean"]["input"]>
  role?: InputMaybe<EUserRole>
  searchQuery?: InputMaybe<Scalars["String"]["input"]>
}

export type UserIn = {
  email: Scalars["String"]["input"]
  isAdmin: Scalars["Boolean"]["input"]
  name: Scalars["String"]["input"]
  patronymic?: InputMaybe<Scalars["String"]["input"]>
  role: EUserRole
  surname: Scalars["String"]["input"]
}

export type UserInvalidInputError = InvalidInputError | User

export type UserObjectAlreadyExistsErrorObjectNotFoundError =
  ObjectAlreadyExistsError | ObjectNotFoundError | User

export type UserObjectNotFoundError = ObjectNotFoundError | User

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

export type XlsxFile = {
  __typename?: "XlsxFile"
  content: Scalars["String"]["output"]
  filename: Scalars["String"]["output"]
}
