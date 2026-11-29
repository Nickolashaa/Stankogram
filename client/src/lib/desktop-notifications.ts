import { ref } from "vue"

const isSupported = typeof window !== "undefined" && "Notification" in window

export const notificationPermission = ref<NotificationPermission>(
  isSupported ? Notification.permission : "denied",
)

export async function requestNotificationPermission() {
  if (!isSupported) {
    return
  }
  notificationPermission.value = await Notification.requestPermission()
}

export function isPageInactive() {
  return document.visibilityState === "hidden" || !document.hasFocus()
}

export function showDesktopNotification(options: {
  title: string
  body: string
  icon?: string | null
  tag: string
  onClick: () => void
}) {
  if (!isSupported || Notification.permission !== "granted") {
    return
  }

  const notification = new Notification(options.title, {
    body: options.body,
    icon: options.icon ?? "/favicon.ico",
    tag: options.tag,
  })

  notification.onclick = () => {
    window.focus()
    options.onClick()
    notification.close()
  }
}

let audioContext: AudioContext | null = null

export function playMessageSound() {
  try {
    audioContext ??= new AudioContext()
    const context = audioContext
    if (context.state === "suspended") {
      context.resume()
    }

    const start = context.currentTime
    const gain = context.createGain()
    gain.connect(context.destination)
    gain.gain.setValueAtTime(0.0001, start)
    gain.gain.exponentialRampToValueAtTime(0.15, start + 0.02)
    gain.gain.exponentialRampToValueAtTime(0.0001, start + 0.35)

    const tones = [
      { frequency: 880, from: 0, to: 0.1 },
      { frequency: 1320, from: 0.1, to: 0.35 },
    ]
    for (const tone of tones) {
      const oscillator = context.createOscillator()
      oscillator.type = "sine"
      oscillator.frequency.value = tone.frequency
      oscillator.connect(gain)
      oscillator.start(start + tone.from)
      oscillator.stop(start + tone.to)
    }
  } catch {}
}
