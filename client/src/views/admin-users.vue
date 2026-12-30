<script setup lang="ts">
import AdminUsersPage from "@/components/admin-users-page.vue"
import type { EUserRole } from "@/graphql/base-types"

defineProps<{ role?: EUserRole }>()

const pages = [
  { to: "/admin/users", label: "Все" },
  { to: "/admin/users/students", label: "Студенты" },
  { to: "/admin/users/teachers", label: "Преподаватели" },
]
</script>

<template>
  <AdminUsersPage :role="role">
    <nav aria-label="Категории пользователей" class="flex flex-wrap gap-1">
      <RouterLink
        v-for="page in pages"
        :key="page.to"
        v-slot="{ isExactActive, href, navigate }"
        :to="page.to"
        custom
      >
        <a
          :href="href"
          class="press rounded-input px-2 py-2 text-center text-sm font-medium @lg/admin:px-3"
          :class="isExactActive ? 'pill-active' : 'pill-idle'"
          :aria-current="isExactActive ? 'page' : undefined"
          @click="navigate"
          >{{ page.label }}</a
        >
      </RouterLink>
    </nav>
  </AdminUsersPage>
</template>
