<script setup lang="ts">
import CollapsiblePanel from "@/components/collapsible-panel.vue"
import NavIcon from "@/components/nav-icon.vue"

const navItems: {
  to: string
  label: string
  icon: "users" | "chats" | "graduation" | "chart" | "calendar"
}[] = [
  { to: "/admin/users", label: "Пользователи", icon: "users" },
  { to: "/admin/chats", label: "Групповые чаты", icon: "chats" },
  { to: "/admin/groups", label: "Учебные чаты", icon: "graduation" },
  { to: "/admin/schedule", label: "Расписание", icon: "calendar" },
  { to: "/admin/stats", label: "Статистика", icon: "chart" },
]
</script>

<template>
  <CollapsiblePanel panel="admin" label="Админ панель" v-slot="{ expanded }">
    <nav
      aria-label="Администрирование"
      class="max-lg:glass max-lg:hairline-b flex shrink-0 gap-1.5 overflow-x-auto px-3 py-3 [@media(max-height:450px)]:py-1 lg:px-1 lg:pt-0 lg:flex-1 lg:flex-col lg:overflow-visible"
    >
      <RouterLink
        v-for="item in navItems"
        :key="item.to"
        v-slot="{ isActive, href, navigate }"
        :to="item.to"
        custom
      >
        <a
          :href="href"
          :title="item.label"
          :aria-label="item.label"
          class="press group flex shrink-0 cursor-pointer items-center gap-3 rounded-card px-2.5 py-2.5 text-[15px] font-medium"
          :class="isActive ? 'pill-active' : 'pill-idle'"
          @click="navigate"
        >
          <span
            class="flex h-9 w-9 shrink-0 items-center justify-center rounded-input transition-all duration-200"
            :class="
              isActive ? 'accent-surface glow-accent text-bg' : 'chip-idle group-hover:text-main'
            "
          >
            <NavIcon :name="item.icon" :size="18" />
          </span>
          <span v-show="expanded" class="whitespace-nowrap lg:whitespace-normal">{{
            item.label
          }}</span>
        </a>
      </RouterLink>

      <a
        href="/admin-guide.pdf"
        title="Скачать инструкцию"
        aria-label="Скачать инструкцию"
        download="Инструкция администратора.pdf"
        type="application/pdf"
        class="press group flex shrink-0 cursor-pointer items-center gap-3 rounded-card px-2.5 py-2.5 text-[15px] font-medium pill-idle lg:mt-auto"
      >
        <span
          class="chip-idle flex h-9 w-9 shrink-0 items-center justify-center rounded-input transition-all duration-200 group-hover:text-main"
        >
          <NavIcon name="download" :size="18" />
        </span>
        <span v-show="expanded" class="whitespace-nowrap lg:whitespace-normal">Инструкция</span>
      </a>
    </nav>
  </CollapsiblePanel>
</template>
