import { defineStore } from "pinia"
import { ref } from "vue"
import { useStorage } from "@vueuse/core"
import { apolloClient } from "@/api"
import { mutateWithFile } from "@/api/upload"
import { prepareAvatar } from "@/lib/media"
import { LoginDocument } from "@/graphql/mutations/auth/login.generated"
import { RefreshDocument } from "@/graphql/mutations/auth/refresh.generated"
import { LogoutDocument } from "@/graphql/mutations/auth/logout.generated"
import { UserResetPasswordRequestDocument } from "@/graphql/mutations/auth/user-reset-password-request.generated"
import { UserResetPasswordConfirmDocument } from "@/graphql/mutations/auth/user-reset-password-confirm.generated"
import {
  UserAvatarUpdateDocument,
  type UserAvatarUpdateMutation,
} from "@/graphql/mutations/auth/user-avatar-update.generated"
import { UserAvatarDeleteDocument } from "@/graphql/mutations/auth/user-avatar-delete.generated"
import { MeDocument } from "@/graphql/queries/auth/me.generated"
import type { UserFieldsFragment } from "@/graphql/fragments/auth.generated"

const ACCESS_TOKEN_KEY = "accessToken"
const NETWORK_ERROR_MESSAGE = "Не удалось связаться с сервером"

export const useAuthStore = defineStore("auth", () => {
  const user = ref<UserFieldsFragment>()
  const accessToken = useStorage<string | undefined>(ACCESS_TOKEN_KEY, undefined)

  let userRequest: Promise<void> | null = null
  let refreshRequest: Promise<void> | null = null

  async function fetchUser() {
    const { data } = await apolloClient.query({
      query: MeDocument,
      fetchPolicy: "network-only",
    })
    user.value = data.me.__typename === "User" ? data.me : undefined
  }

  async function ensureUser() {
    if (user.value !== undefined || accessToken.value === undefined) {
      return
    }

    userRequest ??= fetchUser()
      .catch(() => {})
      .finally(() => {
        userRequest = null
      })

    await userRequest
  }

  async function login(email: string, password: string) {
    const { data } = await apolloClient
      .mutate({
        mutation: LoginDocument,
        variables: { input: { email, password } },
      })
      .catch(() => {
        throw new Error(NETWORK_ERROR_MESSAGE)
      })

    if (data === undefined || data === null || data.login.__typename !== "JWTs") {
      throw new Error(data?.login.message ?? "Неверный email или пароль")
    }

    accessToken.value = data.login.accessToken

    await fetchUser()
  }

  async function requestPasswordReset(email: string) {
    const { data } = await apolloClient
      .mutate({
        mutation: UserResetPasswordRequestDocument,
        variables: { email },
      })
      .catch(() => {
        throw new Error(NETWORK_ERROR_MESSAGE)
      })

    if (data?.userResetPasswordRequest) {
      throw new Error(data.userResetPasswordRequest.message)
    }
  }

  async function confirmPasswordReset(id: number, code: string) {
    const { data } = await apolloClient.mutate({
      mutation: UserResetPasswordConfirmDocument,
      variables: { id, code },
    })

    if (data?.userResetPasswordConfirm) {
      throw new Error(data.userResetPasswordConfirm.message)
    }
  }

  async function updateAvatar(file: File) {
    const data = await mutateWithFile<UserAvatarUpdateMutation>(
      UserAvatarUpdateDocument,
      await prepareAvatar(file),
    )

    if (data.userAvatarUpdate.__typename !== "User") {
      throw new Error(data.userAvatarUpdate.message)
    }

    user.value = data.userAvatarUpdate
  }

  async function deleteAvatar() {
    const { data } = await apolloClient.mutate({ mutation: UserAvatarDeleteDocument })

    if (data === undefined || data === null) {
      throw new Error("Не удалось удалить фото")
    }

    user.value = data.userAvatarDelete
  }

  async function logout() {
    try {
      await apolloClient.mutate({ mutation: LogoutDocument })
    } catch {}
    accessToken.value = undefined
    user.value = undefined
    await apolloClient.clearStore()
  }

  async function rotateTokens() {
    const { data } = await apolloClient.mutate({ mutation: RefreshDocument })

    if (data === undefined || data === null || data.refresh.__typename !== "JWTs") {
      accessToken.value = undefined
      user.value = undefined
      return
    }

    accessToken.value = data.refresh.accessToken
  }

  async function refresh() {
    refreshRequest ??= rotateTokens().finally(() => {
      refreshRequest = null
    })

    await refreshRequest
  }

  return {
    login,
    logout,
    requestPasswordReset,
    confirmPasswordReset,
    updateAvatar,
    deleteAvatar,
    user,
    accessToken,
    ensureUser,
    fetchUser,
    refresh,
  }
})
