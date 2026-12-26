<script setup lang="ts">
import { EUserRole } from "@/graphql/base-types"
import type { UserFieldsFragment } from "@/graphql/fragments/auth.generated"
import { userBadges } from "@/lib/badges"
import { formatDateTime, fullName, initials } from "@/lib/format"
import { presenceLabel } from "@/lib/presence"
import Modal from "@/components/modal.vue"
import Avatar from "@/components/avatar.vue"
import Badge from "@/components/badge.vue"
import Button from "@/components/button.vue"
import NavIcon from "@/components/nav-icon.vue"

defineProps<{
  user: UserFieldsFragment | null
}>()

const emit = defineEmits<{
  close: []
  edit: [user: UserFieldsFragment]
  delete: [user: UserFieldsFragment]
  toggleBlock: [user: UserFieldsFragment]
  resetPassword: [user: UserFieldsFragment]
}>()
</script>

<template>
  <Modal :open="user !== null" @close="emit('close')">
    <div
      v-if="user"
      class="glass-strong hairline shadow-float flex max-h-[calc(100dvh-2rem)] w-full max-w-md animate-pop flex-col gap-6 overflow-y-auto rounded-card p-5 sm:max-h-[85vh] sm:p-8"
    >
      <div class="flex items-start gap-4">
        <Avatar
          :label="initials(user)"
          :src="user.avatarUrl"
          :name="fullName(user)"
          size="lg"
          :online="user.isOnline"
        />
        <div class="flex min-w-0 flex-1 flex-col gap-1.5">
          <h2 class="m-0 text-xl font-semibold tracking-tight text-main">{{ fullName(user) }}</h2>
          <span
            class="text-sm"
            :class="user.isOnline ? 'text-green-600 dark:text-green-400' : 'text-second'"
          >
            {{ presenceLabel(user) }}
          </span>
          <div class="flex flex-wrap gap-1.5">
            <Badge
              v-for="badge in userBadges(user)"
              :key="badge.label"
              :variant="badge.variant"
              :label="badge.label"
            />
          </div>
        </div>
        <button
          type="button"
          class="press flex h-9 w-9 shrink-0 cursor-pointer items-center justify-center rounded-full text-second hover:bg-main/6 hover:text-main"
          aria-label="Закрыть"
          @click="emit('close')"
        >
          <NavIcon name="cancel" />
        </button>
      </div>

      <dl class="m-0 grid grid-cols-[auto_1fr] gap-x-6 gap-y-3 text-[15px]">
        <dt class="text-second">ID</dt>
        <dd class="m-0 text-main">{{ user.id }}</dd>
        <dt class="text-second">Email</dt>
        <dd class="m-0 min-w-0 break-all text-main">{{ user.email }}</dd>
        <template v-if="user.role === EUserRole.Student">
          <dt class="text-second">Учебная группа</dt>
          <dd class="m-0 text-main">{{ user.universityGroup?.title ?? "—" }}</dd>
        </template>
        <dt class="text-second">Администратор</dt>
        <dd class="m-0 text-main">{{ user.isAdmin ? "Да" : "Нет" }}</dd>
        <dt class="text-second">Статус</dt>
        <dd class="m-0 text-main">{{ user.isBlocked ? "Заблокирован" : "Активен" }}</dd>
        <dt class="text-second">Создан</dt>
        <dd class="m-0 text-main">{{ formatDateTime(user.createdAt) }}</dd>
        <dt class="text-second">Обновлён</dt>
        <dd class="m-0 text-main">{{ formatDateTime(user.updatedAt) }}</dd>
      </dl>

      <div class="flex gap-2">
        <Button
          type="button"
          variant="soft"
          class="flex-1"
          icon="key"
          :short-mode="false"
          @click="emit('resetPassword', user)"
        >
          Сбросить пароль
        </Button>
        <Button
          type="button"
          class="flex-1"
          :variant="user.isBlocked ? 'soft' : 'danger'"
          :icon="user.isBlocked ? 'unlock' : 'lock'"
          :short-mode="false"
          @click="emit('toggleBlock', user)"
        >
          {{ user.isBlocked ? "Разблокировать" : "Заблокировать" }}
        </Button>
      </div>

      <div class="flex gap-2">
        <Button
          type="button"
          variant="danger"
          class="flex-1"
          icon="delete"
          :short-mode="false"
          @click="emit('delete', user)"
        >
          Удалить
        </Button>
        <Button
          type="button"
          class="flex-[2]"
          icon="edit"
          :short-mode="false"
          @click="emit('edit', user)"
        >
          Редактировать
        </Button>
      </div>
    </div>
  </Modal>
</template>
