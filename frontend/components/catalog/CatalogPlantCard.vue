<template>
  <NuxtLink
    :to="`/p/${record.slug}`"
    class="group flex h-full min-h-[44px] flex-col overflow-hidden rounded-2xl border border-edge bg-surface-elevated/90 shadow-[0_2px_24px_-8px_rgb(62_53_53/0.12)] ring-1 ring-edge/60 transition motion-safe:duration-200 hover:-translate-y-0.5 hover:border-primary-muted hover:shadow-[0_14px_38px_-14px_rgb(62_53_53/0.16)] hover:ring-primary/25 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 motion-reduce:hover:translate-y-0"
  >
    <div class="relative aspect-[5/3] w-full overflow-hidden bg-surface-base">
      <div class="absolute inset-0" :style="{ backgroundImage: record.coverFallback }" aria-hidden="true" />
      <img
        v-if="record.coverPhoto && !imgBroken"
        :src="record.coverPhoto"
        alt=""
        width="640"
        height="384"
        loading="lazy"
        decoding="async"
        class="relative z-[1] h-full w-full object-cover object-center motion-safe:transition motion-safe:duration-500 group-hover:scale-[1.03] motion-reduce:group-hover:scale-100"
        @error="imgBroken = true"
      >
    </div>

    <div class="flex flex-1 flex-col gap-3 p-4 sm:p-5">
      <div>
        <h2 class="text-lg font-semibold leading-snug tracking-tight text-ink group-hover:text-primary motion-safe:transition-colors">
          {{ record.commonName }}
        </h2>
        <p class="mt-1 text-xs text-ink-muted">
          学名 · {{ scientificLine }}
        </p>
      </div>

      <template v-if="variant === 'atlas'">
        <dl class="grid gap-2 text-xs">
          <div class="flex flex-wrap items-baseline gap-x-2 gap-y-1">
            <dt class="font-semibold uppercase tracking-wider text-primary-muted">花期标签</dt>
            <dd class="text-ink">
              <template v-if="record.bloomSeasonTags.length">
                <span
                  v-for="t in record.bloomSeasonTags"
                  :key="t"
                  class="mr-1.5 mb-1 inline-block rounded-full bg-primary-muted/55 px-2 py-0.5 text-[11px] font-medium text-ink"
                >
                  {{ t }}
                </span>
              </template>
              <span v-else class="italic text-ink-muted">{{ CATALOG_FIELD_MISSING }}</span>
            </dd>
          </div>
          <div class="flex flex-wrap items-baseline gap-x-2 gap-y-1">
            <dt class="font-semibold uppercase tracking-wider text-primary-muted">生活型</dt>
            <dd :class="record.plantHabit ? 'text-ink' : 'italic text-ink-muted'">
              {{ record.plantHabit ?? CATALOG_FIELD_MISSING }}
            </dd>
          </div>
          <div class="flex flex-wrap items-baseline gap-x-2 gap-y-1">
            <dt class="font-semibold uppercase tracking-wider text-primary-muted">月份区间</dt>
            <dd class="italic text-ink-muted">{{ CATALOG_FIELD_MISSING }}（bloom_month_* 待 API）</dd>
          </div>
        </dl>
      </template>

      <p v-else class="line-clamp-3 text-sm leading-relaxed text-ink-muted">
        {{ record.introversion }}
      </p>

      <div class="mt-auto flex flex-wrap items-center gap-2 border-t border-edge/80 pt-3">
        <span class="text-[11px] font-medium uppercase tracking-wider text-primary">花语</span>
        <span class="line-clamp-1 text-sm font-medium text-ink">{{ record.floriography }}</span>
      </div>
    </div>
  </NuxtLink>
</template>

<script setup lang="ts">
import type { CuratedCatalogRecord } from '~/constants/curated-catalog'
import { CATALOG_FIELD_MISSING } from '~/constants/curated-catalog'

const props = withDefaults(
  defineProps<{
    record: CuratedCatalogRecord
    variant?: 'browse' | 'atlas'
  }>(),
  { variant: 'browse' },
)

const imgBroken = ref(false)
watch(
  () => props.record.slug,
  () => {
    imgBroken.value = false
  },
)

const scientificLine = computed(() => CATALOG_FIELD_MISSING)
</script>
