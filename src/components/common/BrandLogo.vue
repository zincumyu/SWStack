<template>
  <span
    class="sw-logo"
    :class="[`size-${size}`, { ambient, pushing }]"
    aria-hidden="true"
    @click="triggerPush"
  >
    <svg class="sw-logo-svg" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient :id="bgGradId" x1="4" y1="2" x2="36" y2="38" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#df7818" />
          <stop offset="55%" stop-color="#c2570a" />
          <stop offset="100%" stop-color="#963b06" />
        </linearGradient>
        <linearGradient
          :id="sheenGradId"
          x1="20"
          y1="1"
          x2="20"
          y2="20"
          gradientUnits="userSpaceOnUse"
        >
          <stop offset="0%" stop-color="#ffffff" stop-opacity="0.24" />
          <stop offset="100%" stop-color="#ffffff" stop-opacity="0" />
        </linearGradient>
      </defs>

      <!-- Sculpted squircle badge -->
      <rect class="logo-bg" x="1" y="1" width="38" height="38" rx="9" :fill="`url(#${bgGradId})`" />
      <rect
        x="1.5"
        y="1.5"
        width="37"
        height="37"
        rx="8.5"
        :fill="`url(#${sheenGradId})`"
        stroke="#ffffff"
        stroke-opacity="0.16"
      />

      <!-- Bottom U-shaped stack tray -->
      <path
        class="stack-tray"
        d="M9.5 23.2V28.6C9.5 30.2 10.8 31.5 12.4 31.5H27.6C29.2 31.5 30.5 30.2 30.5 28.6V23.2"
        stroke="#FFF8EE"
        stroke-width="2.6"
        stroke-linecap="round"
        stroke-linejoin="round"
      />

      <!-- Layer 1: grounded base slab -->
      <rect
        class="stack-layer layer-1"
        x="13.2"
        y="25.2"
        width="13.6"
        height="3"
        rx="1.5"
        fill="#FFF8EE"
      />

      <!-- Layer 2: mid kinetic slab -->
      <rect
        class="stack-layer layer-2"
        x="13.4"
        y="19.8"
        width="13.6"
        height="3"
        rx="1.5"
        fill="#FFEAD0"
      />

      <!-- Layer 3: top active knowledge slab -->
      <rect
        class="stack-layer layer-3"
        x="13.8"
        y="14.1"
        width="13.6"
        height="3"
        rx="1.5"
        fill="#FFFFFF"
      />

      <!-- Floating campus spark -->
      <path
        class="stack-spark"
        d="M30.4 6.2L31.45 9.05L34.3 10.1L31.45 11.15L30.4 14L29.35 11.15L26.5 10.1L29.35 9.05L30.4 6.2Z"
        fill="#FDE68A"
      />
    </svg>
  </span>
</template>

<script lang="ts">
let logoInstanceCounter = 0
</script>

<script setup lang="ts">
import { onBeforeUnmount, ref } from 'vue'

withDefaults(
  defineProps<{
    size?: 'sm' | 'md' | 'lg'
    ambient?: boolean
  }>(),
  {
    size: 'sm',
    ambient: false,
  },
)

const uid = ++logoInstanceCounter
const bgGradId = `sw-bg-${uid}`
const sheenGradId = `sw-sheen-${uid}`

const pushing = ref(false)
let pushTimer: number | null = null

function triggerPush(): void {
  if (pushTimer !== null) {
    window.clearTimeout(pushTimer)
  }
  pushing.value = false
  window.requestAnimationFrame(() => {
    pushing.value = true
    pushTimer = window.setTimeout(() => {
      pushing.value = false
      pushTimer = null
    }, 580)
  })
}

onBeforeUnmount(() => {
  if (pushTimer !== null) {
    window.clearTimeout(pushTimer)
  }
})

defineExpose({ triggerPush })
</script>

<style scoped>
.sw-logo {
  display: inline-flex;
  flex: 0 0 auto;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  line-height: 0;
  filter: drop-shadow(0 1px 2px rgba(140, 56, 6, 0.24));
  transition:
    transform 220ms cubic-bezier(0.34, 1.56, 0.64, 1),
    filter 200ms ease;
}

.sw-logo.size-sm {
  width: 31px;
  height: 31px;
}

.sw-logo.size-md {
  width: 38px;
  height: 38px;
}

.sw-logo.size-lg {
  width: 46px;
  height: 46px;
}

.sw-logo-svg {
  width: 100%;
  height: 100%;
  overflow: visible;
}

.stack-tray {
  transform-origin: 20px 31px;
  transition: transform 240ms cubic-bezier(0.34, 1.56, 0.64, 1);
}

.stack-layer {
  transition:
    transform 280ms cubic-bezier(0.34, 1.56, 0.64, 1),
    opacity 200ms ease;
}

.layer-1 {
  transform-origin: 20px 26.7px;
}

.layer-2 {
  transform-origin: 15px 21.3px;
  transform: rotate(-6deg);
}

.layer-3 {
  transform-origin: 15px 15.6px;
  transform: rotate(-13deg);
}

.stack-spark {
  transform-origin: 30.4px 10.1px;
  transition:
    transform 320ms cubic-bezier(0.34, 1.56, 0.64, 1),
    filter 220ms ease;
}

/* Hover: kinetic stack fan-out + spark spin */
.sw-logo:hover,
:global(.brand:hover) .sw-logo,
:global(.footer-brand-link:hover) .sw-logo {
  transform: translateY(-1px);
  filter: drop-shadow(0 3px 8px rgba(184, 80, 10, 0.34));
}

.sw-logo:hover .stack-tray,
:global(.brand:hover) .sw-logo .stack-tray,
:global(.footer-brand-link:hover) .sw-logo .stack-tray {
  transform: scaleX(1.04) translateY(0.5px);
}

.sw-logo:hover .layer-1,
:global(.brand:hover) .sw-logo .layer-1,
:global(.footer-brand-link:hover) .sw-logo .layer-1 {
  transform: translateY(-0.8px);
}

.sw-logo:hover .layer-2,
:global(.brand:hover) .sw-logo .layer-2,
:global(.footer-brand-link:hover) .sw-logo .layer-2 {
  transform: translate(0.6px, -2.4px) rotate(-10deg);
}

.sw-logo:hover .layer-3,
:global(.brand:hover) .sw-logo .layer-3,
:global(.footer-brand-link:hover) .sw-logo .layer-3 {
  transform: translate(1.4px, -4.4px) rotate(-19deg);
}

.sw-logo:hover .stack-spark,
:global(.brand:hover) .sw-logo .stack-spark,
:global(.footer-brand-link:hover) .sw-logo .stack-spark {
  transform: rotate(90deg) scale(1.24);
  filter: drop-shadow(0 0 4px rgba(253, 230, 138, 0.85));
}

/* Ambient subtle breathing for showcase / footer */
.sw-logo.ambient:not(:hover):not(.pushing) .layer-3 {
  animation: sw-float-top 4.6s ease-in-out infinite;
}

.sw-logo.ambient:not(:hover):not(.pushing) .stack-spark {
  animation: sw-spark-twinkle 3.8s ease-in-out infinite;
}

/* Click easter-egg: physical stack push() drop-in */
.sw-logo.pushing .layer-3 {
  animation: sw-push-top 540ms cubic-bezier(0.22, 1.28, 0.36, 1);
}

.sw-logo.pushing .layer-2 {
  animation: sw-push-mid 480ms cubic-bezier(0.22, 1.2, 0.36, 1) 45ms;
}

.sw-logo.pushing .layer-1 {
  animation: sw-push-base 440ms cubic-bezier(0.22, 1.2, 0.36, 1) 85ms;
}

.sw-logo.pushing .stack-tray {
  animation: sw-tray-absorb 460ms ease 80ms;
}

.sw-logo.pushing .stack-spark {
  animation: sw-spark-burst 520ms cubic-bezier(0.34, 1.56, 0.64, 1);
}

@keyframes sw-float-top {
  0%,
  100% {
    transform: rotate(-13deg) translateY(0);
  }
  50% {
    transform: rotate(-16deg) translate(0.6px, -1.6px);
  }
}

@keyframes sw-spark-twinkle {
  0%,
  100% {
    opacity: 0.9;
    transform: scale(1) rotate(0deg);
  }
  50% {
    opacity: 1;
    transform: scale(1.16) rotate(45deg);
  }
}

@keyframes sw-push-top {
  0% {
    transform: translate(2px, -9px) rotate(-25deg);
    opacity: 0.6;
  }
  55% {
    transform: translate(0, 1.6px) rotate(-10deg);
    opacity: 1;
  }
  100% {
    transform: rotate(-13deg);
  }
}

@keyframes sw-push-mid {
  0%,
  100% {
    transform: rotate(-6deg);
  }
  45% {
    transform: translateY(1.8px) rotate(-3deg);
  }
}

@keyframes sw-push-base {
  0%,
  100% {
    transform: translateY(0);
  }
  45% {
    transform: translateY(1.4px);
  }
}

@keyframes sw-tray-absorb {
  0%,
  100% {
    transform: scale(1);
  }
  45% {
    transform: scaleX(1.06) scaleY(0.95);
  }
}

@keyframes sw-spark-burst {
  0% {
    transform: rotate(0deg) scale(1);
  }
  45% {
    transform: rotate(135deg) scale(1.42);
  }
  100% {
    transform: rotate(180deg) scale(1);
  }
}
</style>
