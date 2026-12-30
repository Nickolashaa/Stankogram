<script setup lang="ts">
import AdminPage from "@/components/admin-page.vue"

const pages = [
  { to: "/admin/schedule", label: "По группам" },
  { to: "/admin/schedule/import", label: "Импорт" },
  { to: "/admin/schedule/teachers", label: "Преподаватели" },
  { to: "/admin/schedule/subjects", label: "Предметы" },
]
</script>

<template>
  <AdminPage title="Расписание">
    <nav
      aria-label="Разделы расписания"
      class="grid grid-cols-2 gap-1 @lg/admin:flex @lg/admin:flex-wrap"
    >
      <RouterLink
        v-for="page in pages"
        :key="page.to"
        v-slot="{ isExactActive, href, navigate }"
        :to="page.to"
        custom
      >
        <a
          :href="href"
          class="press rounded-input px-1 @lg/admin:px-3 py-2 text-center text-sm font-medium"
          :class="isExactActive ? 'pill-active' : 'pill-idle'"
          :aria-current="isExactActive ? 'page' : undefined"
          @click="navigate"
          >{{ page.label }}</a
        >
      </RouterLink>
    </nav>
    <RouterView v-slot="{ Component }">
      <KeepAlive include="AdminScheduleImport">
        <component :is="Component" />
      </KeepAlive>
    </RouterView>
  </AdminPage>
</template>
