<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue"
import { storeToRefs } from "pinia"
import { useUserStore } from "@/stores/users"
import { fullName } from "@/lib/format"
import type { UserFieldsFragment } from "@/graphql/fragments/auth.generated"
import type { EUserRole, UserIn } from "@/graphql/base-types"
import Button from "@/components/button.vue"
import AdminPage from "@/components/admin-page.vue"
import AdminUserFilters from "@/components/admin-user-filters.vue"
import AdminUsersTable from "@/components/admin-users-table.vue"
import AdminUserFormDialog from "@/components/admin-user-form-dialog.vue"
import AdminUsersImport from "@/components/admin-users-import.vue"
import UserCredentialsDialog from "@/components/user-credentials-dialog.vue"
import AdminUserCardDialog from "@/components/admin-user-card-dialog.vue"
import { notify } from "@/lib/notify"

const PAGE_SIZE = 20

const userStore = useUserStore()
const { users, totalCount } = storeToRefs(userStore)

const searchQuery = ref("")
const roleFilter = ref<"" | EUserRole>("")
const isAdminFilter = ref<"" | "true" | "false">("")
const isBlockedFilter = ref<"" | "true" | "false">("")
const universityGroupFilter = ref("")

const loading = ref(false)

const filterQuery = computed(() => ({
  searchQuery: searchQuery.value.trim() === "" ? undefined : searchQuery.value.trim(),
  role: roleFilter.value === "" ? undefined : roleFilter.value,
  isAdmin: isAdminFilter.value === "" ? undefined : isAdminFilter.value === "true",
  isBlocked: isBlockedFilter.value === "" ? undefined : isBlockedFilter.value === "true",
  universityGroupId:
    universityGroupFilter.value === ""
      ? undefined
      : universityGroupFilter.value === "none"
        ? null
        : Number(universityGroupFilter.value),
}))

async function fetchUsers() {
  loading.value = true
  try {
    await userStore.fetchUsers(filterQuery.value, PAGE_SIZE, 0)
  } finally {
    loading.value = false
  }
}

async function loadMore() {
  await userStore.fetchUsers(filterQuery.value, PAGE_SIZE, users.value.length, {
    append: true,
  })
}

const canLoadMore = computed(() => !loading.value && users.value.length < totalCount.value)

watch(filterQuery, fetchUsers)

onMounted(fetchUsers)

const credentials = ref<{ email: string; password: string; title: string } | null>(null)

const dialogOpen = ref(false)
const dialogMode = ref<"create" | "edit">("create")
const editingUser = ref<UserFieldsFragment | null>(null)
const saving = ref(false)

function openCreateDialog() {
  dialogMode.value = "create"
  editingUser.value = null
  dialogOpen.value = true
}

const cardUser = ref<UserFieldsFragment | null>(null)

function openEditDialog(user: UserFieldsFragment) {
  cardUser.value = null
  dialogMode.value = "edit"
  editingUser.value = user
  dialogOpen.value = true
}

function closeDialog() {
  dialogOpen.value = false
}

async function handleSubmit(data: UserIn) {
  saving.value = true
  try {
    if (dialogMode.value === "create") {
      const created = await userStore.createUser(data)
      credentials.value = {
        email: created.user.email,
        password: created.password,
        title: "Пользователь создан",
      }
    } else if (editingUser.value !== null) {
      await userStore.updateUser(editingUser.value.id, data)
      notify.success("Данные пользователя обновлены")
    }
  } catch {
    notify.error("Не удалось сохранить пользователя. Проверьте данные и попробуйте ещё раз")
    return
  } finally {
    saving.value = false
  }

  dialogOpen.value = false
  await fetchUsers()
}

async function handleImported() {
  await fetchUsers()
}

async function handleDelete(user: UserFieldsFragment) {
  if (
    !window.confirm(
      `Удалить пользователя ${fullName(user)}?\n\n` +
        "Все его сообщения и файлы будут удалены безвозвратно. " +
        "Чтобы только закрыть доступ, используйте блокировку.",
    )
  ) {
    return
  }

  cardUser.value = null

  try {
    await userStore.deleteUser(user.id)
  } catch {
    notify.error("Не удалось удалить пользователя")
    return
  }

  notify.success("Пользователь удалён")
  await fetchUsers()
}

async function handleResetPassword(user: UserFieldsFragment) {
  if (
    !window.confirm(
      `Сбросить пароль пользователя ${fullName(user)}?\n\n` +
        "Старый пароль перестанет подходить, новый будет показан один раз.",
    )
  ) {
    return
  }

  try {
    const result = await userStore.resetUserPassword(user.id)
    cardUser.value = null
    credentials.value = {
      email: result.user.email,
      password: result.password,
      title: "Пароль сброшен",
    }
  } catch {
    notify.error("Не удалось сбросить пароль")
  }
}

async function handleToggleBlock(user: UserFieldsFragment) {
  const name = fullName(user)
  if (
    !user.isBlocked &&
    !window.confirm(
      `Заблокировать пользователя ${name}?\n\n` +
        "Он не сможет войти, а текущие сессии перестанут работать. " +
        "Сообщения и участие в чатах сохранятся.",
    )
  ) {
    return
  }

  try {
    const updated = user.isBlocked
      ? await userStore.unblockUser(user.id)
      : await userStore.blockUser(user.id)
    if (cardUser.value?.id === updated.id) {
      cardUser.value = updated
    }
  } catch (error) {
    notify.error(
      error instanceof Error && error.message !== ""
        ? error.message
        : "Не удалось изменить статус пользователя",
    )
    return
  }

  notify.success(user.isBlocked ? `${name} разблокирован` : `${name} заблокирован`)
  await fetchUsers()
}
</script>

<template>
  <AdminPage
    title="Пользователи"
    :total="totalCount"
    :can-load-more="canLoadMore"
    :load-more="loadMore"
  >
    <template #actions>
      <AdminUsersImport @imported="handleImported" />
      <Button icon="plus" :short-mode="false" class="w-full sm:w-auto" @click="openCreateDialog"
        >Создать пользователя</Button
      >
    </template>

    <AdminUserFilters
      v-model:search="searchQuery"
      v-model:role="roleFilter"
      v-model:is-admin="isAdminFilter"
      v-model:is-blocked="isBlockedFilter"
      v-model:university-group="universityGroupFilter"
    />

    <AdminUsersTable
      :users="users"
      @open="cardUser = $event"
      @edit="openEditDialog"
      @delete="handleDelete"
      @toggle-block="handleToggleBlock"
      @reset-password="handleResetPassword"
    />

    <AdminUserCardDialog
      :user="cardUser"
      @close="cardUser = null"
      @edit="openEditDialog"
      @delete="handleDelete"
      @toggle-block="handleToggleBlock"
      @reset-password="handleResetPassword"
    />

    <UserCredentialsDialog
      :open="credentials !== null"
      :email="credentials?.email ?? ''"
      :password="credentials?.password ?? ''"
      :title="credentials?.title"
      @close="credentials = null"
    />

    <AdminUserFormDialog
      :open="dialogOpen"
      :title="dialogMode === 'create' ? 'Новый пользователь' : 'Редактирование пользователя'"
      :initial-user="editingUser"
      :submitting="saving"
      @close="closeDialog"
      @submit="handleSubmit"
    />
  </AdminPage>
</template>
