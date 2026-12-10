<script setup lang="ts">
import { ref } from "vue"
import type { UserFieldsFragment } from "@/graphql/fragments/auth.generated"
import { roleLabels } from "@/lib/roles"
import { fullName } from "@/lib/format"
import Badge from "@/components/badge.vue"
import ContextMenu from "@/components/context-menu.vue"

const props = defineProps<{
  users: UserFieldsFragment[]
}>()

const emit = defineEmits<{
  open: [user: UserFieldsFragment]
  edit: [user: UserFieldsFragment]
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
  <div class="glass hairline shadow-card overflow-x-auto rounded-card">
    <table class="w-full border-collapse text-left text-[15px]">
      <thead>
        <tr class="hairline-b text-xs font-semibold tracking-wider text-second uppercase">
          <th class="px-5 py-3 font-medium">ID</th>
          <th class="px-5 py-3 font-medium">ФИО</th>
          <th class="px-5 py-3 font-medium">Email</th>
          <th class="px-5 py-3 font-medium">Роль</th>
          <th class="px-5 py-3 font-medium">Группа</th>
          <th class="px-5 py-3 font-medium">Админ</th>
          <th class="px-5 py-3 font-medium">Статус</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="user in props.users"
          :key="user.id"
          class="hairline-b cursor-pointer transition-colors duration-150 last:border-0 hover:bg-main/5"
          @click="emit('open', user)"
          @contextmenu="openContextMenu($event, user)"
        >
          <td class="px-5 py-3 text-second">{{ user.id }}</td>
          <td class="px-5 py-3 text-main">{{ fullName(user) }}</td>
          <td class="px-5 py-3 text-main">{{ user.email }}</td>
          <td class="px-5 py-3 text-main">
            <Badge variant="role" :label="roleLabels[user.role]" />
          </td>
          <td class="px-5 py-3 text-main">{{ user.universityGroup?.title ?? "—" }}</td>
          <td class="px-5 py-3 text-main">{{ user.isAdmin ? "Да" : "Нет" }}</td>
          <td class="px-5 py-3 text-main">
            <Badge v-if="user.isBlocked" variant="blocked" label="Заблокирован" />
            <span v-else class="text-second">Активен</span>
          </td>
        </tr>
        <tr v-if="props.users.length === 0">
          <td colspan="7" class="px-5 py-8 text-center text-sm text-second">
            Пользователи не найдены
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
