<script setup lang="ts">
import { ref } from "vue"
import type { UserFieldsFragment } from "@/graphql/fragments/auth.generated"
import { roleLabels } from "@/lib/roles"
import { fullName } from "@/lib/format"
import Badge from "@/components/badge.vue"
import NavIcon from "@/components/nav-icon.vue"
import ContextMenu from "@/components/context-menu.vue"

defineProps<{
  users: UserFieldsFragment[]
  showGroup: boolean
  loading: boolean
  failed: boolean
}>()

const emit = defineEmits<{
  open: [user: UserFieldsFragment]
  edit: [user: UserFieldsFragment]
  editGroup: [user: UserFieldsFragment]
  delete: [user: UserFieldsFragment]
  toggleBlock: [user: UserFieldsFragment]
  resetPassword: [user: UserFieldsFragment]
}>()

type UserContextMenu = {
  x: number
  y: number
  user: UserFieldsFragment
}

const contextMenu = ref<UserContextMenu | null>(null)

function closeContextMenu() {
  contextMenu.value = null
}

function openContextMenu(event: MouseEvent, user: UserFieldsFragment) {
  event.preventDefault()
  contextMenu.value = {
    x: event.clientX,
    y: event.clientY,
    user,
  }
}

function handleOpen() {
  const user = contextMenu.value?.user
  closeContextMenu()
  if (user !== undefined) {
    emit("open", user)
  }
}

function handleEdit() {
  const user = contextMenu.value?.user
  closeContextMenu()
  if (user !== undefined) {
    emit("edit", user)
  }
}

function handleResetPassword() {
  const user = contextMenu.value?.user
  closeContextMenu()
  if (user !== undefined) {
    emit("resetPassword", user)
  }
}

function handleToggleBlock() {
  const user = contextMenu.value?.user
  closeContextMenu()
  if (user !== undefined) {
    emit("toggleBlock", user)
  }
}

function handleDelete() {
  const user = contextMenu.value?.user
  closeContextMenu()
  if (user !== undefined) {
    emit("delete", user)
  }
}
</script>

<template>
  <div v-if="users.length || !failed" class="glass hairline shadow-card rounded-card @container">
    <table
      class="w-full @max-2xl:block @max-2xl:[&>tbody]:block border-collapse text-left text-[15px]"
    >
      <thead class="@max-2xl:hidden">
        <tr
          class="hairline-b text-xs tracking-wider text-second uppercase [&>th]:px-3 [&>th]:py-3 [&>th]:font-medium @4xl:[&>th]:px-5"
        >
          <th>ID</th>
          <th>ФИО<span class="@4xl:hidden"> и email</span></th>
          <th class="@max-4xl:hidden">Email</th>
          <th v-if="showGroup">Группа</th>
          <th>Роль</th>
          <th>Админ</th>
          <th>Статус</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="user in users"
          :key="user.id"
          class="hairline-b cursor-pointer text-main transition-colors duration-150 last:border-0 hover:bg-main/5 @max-2xl:flex @max-2xl:flex-wrap @max-2xl:items-center @max-2xl:gap-x-3 @max-2xl:gap-y-2 @max-2xl:px-4 @max-2xl:py-3 @max-2xl:text-sm @2xl:[&>td]:px-3 @2xl:[&>td]:py-3 @4xl:[&>td]:px-5"
          @click="emit('open', user)"
          @contextmenu="openContextMenu($event, user)"
        >
          <td class="text-second @max-2xl:text-xs">
            <span class="@2xl:hidden">#</span>{{ user.id }}
          </td>
          <td class="[overflow-wrap:anywhere] @max-2xl:order-first @max-2xl:w-full">
            <span class="font-medium">{{ fullName(user) }}</span>
            <span class="mt-0.5 block text-sm text-second @4xl:hidden">{{ user.email }}</span>
          </td>
          <td class="[overflow-wrap:anywhere] @max-4xl:hidden">{{ user.email }}</td>
          <td v-if="showGroup" class="@max-2xl:order-last @max-2xl:w-full">
            <button
              type="button"
              class="group focus-ring flex w-full cursor-pointer items-center justify-between gap-2 rounded-input py-1 text-left hover:text-accent @2xl:min-w-30"
              :aria-label="'Изменить группу — ' + fullName(user)"
              @click.stop="emit('editGroup', user)"
            >
              <span v-if="user.universityGroup" class="font-medium [overflow-wrap:anywhere]">{{
                user.universityGroup.title
              }}</span>
              <span v-else class="text-second">Без группы</span>
              <NavIcon name="edit" :size="16" class="text-second group-hover:text-accent" />
            </button>
          </td>
          <td>
            <Badge variant="role" :label="roleLabels[user.role]" />
          </td>
          <td>
            <span class="text-second @2xl:hidden">Админ: </span>{{ user.isAdmin ? "Да" : "Нет" }}
          </td>
          <td>
            <Badge v-if="user.isBlocked" variant="blocked" label="Заблокирован" />
            <span v-else class="text-second">Активен</span>
          </td>
        </tr>
        <tr v-if="users.length === 0">
          <td :colspan="showGroup ? 7 : 6" class="px-5 py-8 text-center text-sm text-second">
            {{ loading ? "Загрузка…" : "Пользователи не найдены" }}
          </td>
        </tr>
      </tbody>
    </table>

    <ContextMenu
      v-if="contextMenu"
      :x="contextMenu.x"
      :y="contextMenu.y"
      class="w-56"
      @close="closeContextMenu"
    >
      <span class="truncate px-3 pt-1.5 pb-2 text-xs font-semibold text-second">
        {{ fullName(contextMenu.user) }}
      </span>

      <button
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-left text-sm text-main hover:bg-main/6"
        @click="handleOpen"
      >
        Открыть карточку
      </button>

      <button
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-left text-sm text-main hover:bg-main/6"
        @click="handleEdit"
      >
        Редактировать
      </button>

      <button
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-left text-sm text-main hover:bg-main/6"
        @click="handleResetPassword"
      >
        Сбросить пароль
      </button>

      <button
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-left text-sm text-main hover:bg-main/6"
        @click="handleToggleBlock"
      >
        {{ contextMenu.user.isBlocked ? "Разблокировать" : "Заблокировать" }}
      </button>

      <button
        type="button"
        class="press cursor-pointer rounded-input px-3 py-2 text-left text-sm text-red-600 hover:bg-red-500/12 dark:text-red-400"
        @click="handleDelete"
      >
        Удалить
      </button>
    </ContextMenu>
  </div>
</template>
