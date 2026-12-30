<script setup lang="ts">
export type IconName =
  | "info"
  | "home"
  | "chats"
  | "calendar"
  | "users"
  | "admin"
  | "logout"
  | "login"
  | "cancel"
  | "send"
  | "help"
  | "arrow-right"
  | "save"
  | "plus"
  | "edit"
  | "delete"
  | "mute"
  | "unmute"
  | "crown"
  | "code"
  | "palette"
  | "smile"
  | "upload"
  | "download"
  | "reply"
  | "pin"
  | "list"
  | "play"
  | "image"
  | "file"
  | "clip"
  | "bell"
  | "graduation"
  | "chevron-up"
  | "chevron-down"
  | "queue"
  | "lock"
  | "unlock"
  | "key"
  | "chart"
  | "refresh"

const props = withDefaults(
  defineProps<{
    name: IconName
    size?: number
  }>(),
  {
    size: 20,
  },
)
</script>

<template>
  <svg
    xmlns="http://www.w3.org/2000/svg"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="2"
    stroke-linecap="round"
    stroke-linejoin="round"
    class="shrink-0"
    :style="{ width: `${props.size}px`, height: `${props.size}px` }"
  >
    <template v-if="name === 'home'">
      <path d="M3 11.5 12 4l9 7.5" />
      <path d="M5 10v9a1 1 0 0 0 1 1h4v-6h4v6h4a1 1 0 0 0 1-1v-9" />
    </template>

    <template v-else-if="name === 'info'">
      <circle cx="12" cy="12" r="9" />
      <path d="M12 11v5m0-9v.5" />
    </template>

    <path
      v-else-if="name === 'chats'"
      d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"
    />

    <g v-else-if="name === 'pin'" transform="rotate(40 12 12)">
      <path d="M7 3h10M9 3v7l-4 4v1h14v-1l-4-4V3M12 15v7" />
    </g>

    <path v-else-if="name === 'list'" d="M8 6h13M8 12h13M8 18h13M3 6h.5M3 12h.5M3 18h.5" />

    <template v-else-if="name === 'calendar'">
      <rect x="3" y="5" width="18" height="16" rx="3" />
      <path d="M7 3v4m10-4v4M3 10h18M8 15h2m4 0h2" />
    </template>

    <template v-else-if="name === 'users'">
      <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
      <circle cx="9" cy="7" r="4" />
      <path d="M23 21v-2a4 4 0 0 0-3-3.87" />
      <path d="M16 3.13a4 4 0 0 1 0 7.75" />
    </template>

    <path v-else-if="name === 'admin'" d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />

    <template v-else-if="name === 'logout'">
      <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
      <path d="M16 17l5-5-5-5" />
      <path d="M21 12H9" />
    </template>

    <template v-else-if="name === 'login'">
      <path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4" />
      <polyline points="10 17 15 12 10 7" />
      <line x1="15" y1="12" x2="3" y2="12" />
    </template>

    <template v-else-if="name === 'bell'">
      <path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" />
      <path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" />
    </template>

    <template v-else-if="name === 'cancel'">
      <line x1="18" y1="6" x2="6" y2="18" />
      <line x1="6" y1="6" x2="18" y2="18" />
    </template>

    <template v-else-if="name === 'send'">
      <line x1="22" y1="2" x2="11" y2="13" />
      <polygon points="22 2 15 22 11 13 2 9 22 2" />
    </template>

    <template v-else-if="name === 'help'">
      <circle cx="12" cy="12" r="10" />
      <path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3" />
      <line x1="12" y1="17" x2="12.01" y2="17" />
    </template>

    <template v-else-if="name === 'arrow-right'">
      <line x1="5" y1="12" x2="19" y2="12" />
      <polyline points="12 5 19 12 12 19" />
    </template>

    <polyline v-else-if="name === 'chevron-up'" points="18 15 12 9 6 15" />

    <polyline v-else-if="name === 'chevron-down'" points="6 9 12 15 18 9" />

    <template v-else-if="name === 'queue'">
      <line x1="9" y1="6" x2="20" y2="6" />
      <line x1="9" y1="12" x2="20" y2="12" />
      <line x1="9" y1="18" x2="20" y2="18" />
      <line x1="4" y1="6" x2="4.01" y2="6" />
      <line x1="4" y1="12" x2="4.01" y2="12" />
      <line x1="4" y1="18" x2="4.01" y2="18" />
    </template>

    <polyline v-else-if="name === 'save'" points="20 6 9 17 4 12" />

    <template v-else-if="name === 'plus'">
      <line x1="12" y1="5" x2="12" y2="19" />
      <line x1="5" y1="12" x2="19" y2="12" />
    </template>

    <path v-else-if="name === 'edit'" d="M17 3a2.828 2.828 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5L17 3z" />

    <template v-else-if="name === 'delete'">
      <polyline points="3 6 5 6 21 6" />
      <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
      <line x1="10" y1="11" x2="10" y2="17" />
      <line x1="14" y1="11" x2="14" y2="17" />
    </template>

    <template v-else-if="name === 'mute'">
      <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
      <line x1="23" y1="9" x2="17" y2="15" />
      <line x1="17" y1="9" x2="23" y2="15" />
    </template>

    <template v-else-if="name === 'unmute'">
      <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
      <path d="M15.54 8.46a5 5 0 0 1 0 7.07" />
      <path d="M19.07 4.93a10 10 0 0 1 0 14.14" />
    </template>

    <template v-else-if="name === 'graduation'">
      <path d="M22 10 12 5 2 10l10 5 10-5z" />
      <path d="M6 12v5c3 2.5 9 2.5 12 0v-5" />
      <path d="M22 10v6" />
    </template>

    <template v-else-if="name === 'lock'">
      <rect x="4" y="11" width="16" height="10" rx="2" />
      <path d="M8 11V7a4 4 0 0 1 8 0v4" />
    </template>

    <template v-else-if="name === 'unlock'">
      <rect x="4" y="11" width="16" height="10" rx="2" />
      <path d="M8 11V7a4 4 0 0 1 7.75-1.4" />
    </template>

    <template v-else-if="name === 'refresh'">
      <path d="M20 11a8 8 0 1 0-2.3 5.7" />
      <polyline points="20 4 20 11 13 11" />
    </template>

    <template v-else-if="name === 'chart'">
      <line x1="4" y1="20" x2="20" y2="20" />
      <line x1="7" y1="16" x2="7" y2="11" />
      <line x1="12" y1="16" x2="12" y2="5" />
      <line x1="17" y1="16" x2="17" y2="9" />
    </template>

    <template v-else-if="name === 'key'">
      <circle cx="7.5" cy="15.5" r="4.5" />
      <path d="m10.7 12.3 9.8-9.8" />
      <path d="m16 7 3 3" />
      <path d="m19 4 2 2" />
    </template>

    <template v-else-if="name === 'crown'">
      <path d="m2 4 3 12h14l3-12-6 7-4-7-4 7-6-7z" stroke-linejoin="round" />
      <line x1="5" y1="20" x2="19" y2="20" />
    </template>

    <template v-else-if="name === 'code'">
      <polyline points="16 18 22 12 16 6" />
      <polyline points="8 6 2 12 8 18" />
    </template>

    <template v-else-if="name === 'palette'">
      <path
        d="M12 22a10 10 0 1 1 0-20c5 0 9 3.58 9 8 0 2.5-2 4-4 4-1 0-1.5-.5-2.5-.5S13 14 12 14a2 2 0 0 1 0-4c.83 0 1.5-.67 1.5-1.5S12.83 7 12 7a5 5 0 0 0-5 5 5 5 0 0 0 5 5"
      />
      <circle cx="6.5" cy="11.5" r="1" fill="currentColor" />
      <circle cx="9.5" cy="7.5" r="1" fill="currentColor" />
      <circle cx="14.5" cy="7.5" r="1" fill="currentColor" />
      <circle cx="17.5" cy="11.5" r="1" fill="currentColor" />
    </template>

    <template v-else-if="name === 'smile'">
      <circle cx="12" cy="12" r="9" />
      <path d="M8.5 14.5a4.5 4.5 0 0 0 7 0" />
      <circle cx="9" cy="9.5" r="1" fill="currentColor" stroke="none" />
      <circle cx="15" cy="9.5" r="1" fill="currentColor" stroke="none" />
    </template>

    <template v-else-if="name === 'upload'">
      <path d="M12 16V4" />
      <path d="m7 9 5-5 5 5" />
      <path d="M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3" />
    </template>

    <template v-else-if="name === 'reply'">
      <polyline points="9 17 4 12 9 7" />
      <path d="M4 12h11a5 5 0 0 1 5 5v2" />
    </template>

    <template v-else-if="name === 'download'">
      <path d="M12 4v12" />
      <path d="m7 11 5 5 5-5" />
      <path d="M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3" />
    </template>

    <path
      v-else-if="name === 'play'"
      d="M8 5.5v13l11-6.5-11-6.5z"
      fill="currentColor"
      stroke="none"
    />

    <path
      v-else-if="name === 'clip'"
      d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"
    />

    <template v-else-if="name === 'file'">
      <path d="M14 3H7a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h10a1 1 0 0 0 1-1V7l-4-4z" />
      <path d="M14 3v4h4" />
    </template>

    <template v-else-if="name === 'image'">
      <rect x="3" y="4" width="18" height="16" rx="2" />
      <circle cx="8.5" cy="9.5" r="1.5" />
      <path d="m4 17 4.5-4.5L12 16l3-3 6 5.5" />
    </template>
  </svg>
</template>
