<script setup lang="ts">
import AppBrand from "@/components/app-brand.vue"
import LoginForm from "@/components/login-form.vue"
import PasswordResetForm from "@/components/password-reset-form.vue"
import { ref } from "vue"

const loginEmail = ref("")
</script>

<template>
  <main class="p-4">
    <div
      class="glass-strong hairline shadow-float flex w-full shrink-0 max-w-[400px] animate-rise flex-col gap-5 rounded-card px-4 py-7 sm:gap-7 sm:px-10 sm:py-12"
    >
      <AppBrand />
      <LoginForm v-model:email="loginEmail" />
      <PasswordResetForm :login-email="loginEmail" />
    </div>
  </main>
</template>
