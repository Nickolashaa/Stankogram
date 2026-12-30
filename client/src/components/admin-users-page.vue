<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { refDebounced } from "@vueuse/core"
import { useUserStore } from "@/stores/users"
import { fullName } from "@/lib/format"
import type { UserFieldsFragment } from "@/graphql/fragments/auth.generated"
import { EUserRole, type UserIn, type UserFiltersIn } from "@/graphql/base-types"
import Button from "@/components/button.vue"
import AdminPage from "@/components/admin-page.vue"
import Input from "@/components/input.vue"
import UniversityGroupSelect from "@/components/university-group-select.vue"
import AdminStudentGroupDialog from "@/components/admin-student-group-dialog.vue"
import { useUniversityGroupsQuery } from "@/graphql/queries/universities/university-groups.generated"
import AdminUsersTable from "@/components/admin-users-table.vue"
import AdminUserFormDialog from "@/components/admin-user-form-dialog.vue"
import AdminUsersImport from "@/components/admin-users-import.vue"
import UserCredentialsDialog from "@/components/user-credentials-dialog.vue"
import AdminUserCardDialog from "@/components/admin-user-card-dialog.vue"
import { notify } from "@/lib/notify"

const PAGE_SIZE = 20

const userStore = useUserStore()
const props = defineProps<{ role?: EUserRole }>()
const isStudents = computed(() => props.role === EUserRole.Student)
const search = ref("")
const searchQuery = refDebounced(search, 200)
const groupFilter = ref("")
const directory = useUniversityGroupsQuery(() => ({
  enabled: isStudents.value,
  fetchPolicy: "no-cache",
}))
const groups = computed(() => directory.result.value?.universityGroups ?? [])
const groupStudent = ref<UserFieldsFragment>()
const users = ref<UserFieldsFragment[]>([])
const totalCount = ref(0)
const loading = ref(false)
const failed = ref(false)
let request = 0

const filterQuery = computed<UserFiltersIn>(() => {
  const filters: UserFiltersIn = {
    searchQuery: searchQuery.value.trim() || undefined,
    role: props.role,
  }
  if (isStudents.value && groupFilter.value) {
    filters.universityGroupId = groupFilter.value === "none" ? null : Number(groupFilter.value)
  }
  return filters
})

async function fetchUsers(append = false) {
  const current = ++request
  loading.value = true
  failed.value = false
  try {
    const page = await userStore.queryUsers(
      filterQuery.value,
      PAGE_SIZE,
      append ? users.value.length : 0,
    )
    if (current !== request) return
    users.value = append ? [...users.value, ...page.users] : page.users
    totalCount.value = page.count
  } catch {
    if (current === request) failed.value = true
  } finally {
    if (current === request) loading.value = false
  }
}

const canLoadMore = computed(
  () => !loading.value && !failed.value && users.value.length < totalCount.value,
)

watch(
  filterQuery,
  () => {
    users.value = []
    totalCount.value = 0
    void fetchUsers()
  },
  { immediate: true },
)

function groupUpdated(id: number, group: UserFieldsFragment["universityGroup"]) {
  groupStudent.value = undefined
  if (groupFilter.value) {
    void fetchUsers()
  } else {
    users.value = users.value.map((user) =>
      user.id === id ? { ...user, universityGroup: group } : user,
    )
  }
}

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

watch(
  () => props.role,
  () => {
    groupFilter.value = ""
    groupStudent.value = undefined
    cardUser.value = null
    dialogOpen.value = false
  },
)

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
    :load-more="() => fetchUsers(true)"
  >
    <template #actions>
      <AdminUsersImport @imported="handleImported" />
      <Button
        icon="plus"
        :short-mode="false"
        class="w-full @2xl/admin:w-auto"
        @click="openCreateDialog"
        >Создать пользователя</Button
      >
    </template>

    <slot />

    <div class="flex flex-col gap-3 @lg/admin:flex-row">
      <label class="flex min-w-0 flex-1 flex-col gap-1">
        <span class="text-xs font-semibold tracking-wider text-second uppercase">Поиск</span>
        <Input v-model="search" placeholder="ФИО или email" autofocus />
      </label>
      <div v-if="isStudents" class="flex min-w-0 flex-col gap-1 @lg/admin:w-56">
        <span class="text-xs font-semibold tracking-wider text-second uppercase">Группа</span>
        <UniversityGroupSelect v-model="groupFilter" :groups="groups" filter />
      </div>
    </div>

    <p v-if="isStudents && directory.error.value" class="text-sm text-second">
      Не удалось загрузить учебные группы.
      <button class="cursor-pointer underline" @click="directory.refetch()">Повторить</button>
    </p>

    <AdminUsersTable
      :key="role"
      :users="users"
      :show-group="isStudents"
      :loading="loading"
      :failed="failed"
      @edit-group="groupStudent = $event"
      @open="cardUser = $event"
      @edit="openEditDialog"
      @delete="handleDelete"
      @toggle-block="handleToggleBlock"
      @reset-password="handleResetPassword"
    />

    <p v-if="failed" class="text-center text-sm text-second">
      Не удалось загрузить пользователей.
      <button class="cursor-pointer underline" @click="fetchUsers(!!users.length)">
        Повторить
      </button>
    </p>

    <AdminStudentGroupDialog
      v-if="groupStudent"
      :student="groupStudent"
      :groups="groups"
      :loading="directory.loading.value"
      :failed="!!directory.error.value"
      @retry="directory.refetch()"
      @close="groupStudent = undefined"
      @saved="groupUpdated"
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
      :default-role="role"
      :initial-user="editingUser"
      :submitting="saving"
      @close="closeDialog"
      @submit="handleSubmit"
    />
  </AdminPage>
</template>
