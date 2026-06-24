<template>
  <div class="space-y-5">
    <div>
      <h3 class="catalog-section-label">
        生活型
      </h3>
      <div class="mt-2 flex flex-wrap gap-2">
        <NuxtLink
          :to="buildAtlasLocation({ page: 1, plant_habit: undefined })"
          replace
          :class="!activeHabit ? 'ui-chip-on ui-chip-sm' : 'ui-chip-off ui-chip-sm'"
        >
          全部
        </NuxtLink>
        <NuxtLink
          v-for="habit in plantHabitOptions"
          :key="habit"
          :to="buildAtlasLocation({ page: 1, plant_habit: habit })"
          replace
          :class="activeHabit === habit ? 'ui-chip-on ui-chip-sm' : 'ui-chip-off ui-chip-sm'"
        >
          {{ habit }}
        </NuxtLink>
      </div>
    </div>

    <div>
      <h3 class="catalog-section-label">
        叶质
      </h3>
      <div class="mt-2 flex flex-wrap gap-2">
        <NuxtLink
          :to="buildAtlasLocation({ page: 1, leaf_texture: undefined })"
          replace
          :class="!activeLeafTexture ? 'ui-chip-on ui-chip-sm' : 'ui-chip-off ui-chip-sm'"
        >
          全部
        </NuxtLink>
        <NuxtLink
          v-for="texture in leafTextureOptions"
          :key="texture"
          :to="buildAtlasLocation({ page: 1, leaf_texture: texture })"
          replace
          :class="activeLeafTexture === texture ? 'ui-chip-on ui-chip-sm' : 'ui-chip-off ui-chip-sm'"
        >
          {{ texture }}
        </NuxtLink>
      </div>
    </div>

    <div>
      <h3 class="catalog-section-label">
        落叶性
      </h3>
      <div class="mt-2 flex flex-wrap gap-2">
        <NuxtLink
          :to="buildAtlasLocation({ page: 1, leaf_persistence: undefined })"
          replace
          :class="!activeLeafPersistence ? 'ui-chip-on ui-chip-sm' : 'ui-chip-off ui-chip-sm'"
        >
          全部
        </NuxtLink>
        <NuxtLink
          v-for="persistence in leafPersistenceOptions"
          :key="persistence"
          :to="buildAtlasLocation({ page: 1, leaf_persistence: persistence })"
          replace
          :class="activeLeafPersistence === persistence ? 'ui-chip-on ui-chip-sm' : 'ui-chip-off ui-chip-sm'"
        >
          {{ persistence }}
        </NuxtLink>
      </div>
    </div>

    <div>
      <h3 class="catalog-section-label">
        观赏类型
      </h3>
      <div class="mt-2 flex flex-wrap gap-2">
        <NuxtLink
          v-for="role in displayRoleOptions"
          :key="role"
          :to="toggleDisplayRole(role)"
          replace
          :class="activeDisplayRoles.includes(role) ? 'ui-chip-on ui-chip-sm' : 'ui-chip-off ui-chip-sm'"
        >
          {{ role }}
        </NuxtLink>
      </div>
    </div>

    <NuxtLink
      :to="buildAtlasLocation({
        page: 1,
        plant_habit: undefined,
        leaf_texture: undefined,
        leaf_persistence: undefined,
        display_roles: undefined,
        leaf_phylotaxy: undefined,
        leaf_shape_simple: undefined,
        inflorescence_type: undefined,
        flower_symmetry: undefined,
        flower_colors: undefined,
      })"
      replace
      class="ui-btn-ghost ui-btn-sm w-full"
    >
      清除筛选
    </NuxtLink>
  </div>
</template>

<script setup lang="ts">
const {
  plantHabit,
  leafTexture,
  leafPersistence,
  atlasFilters,
  buildAtlasLocation,
  displayRoleOptions,
  leafTextureOptions,
  leafPersistenceOptions,
  plantHabitOptions,
} = useAtlasQuery()

const activeHabit = computed(() => plantHabit.value)
const activeLeafTexture = computed(() => leafTexture.value)
const activeLeafPersistence = computed(() => leafPersistence.value)
const activeDisplayRoles = computed(() => atlasFilters.value.display_roles ?? [])

function toggleDisplayRole(role: string) {
  const current = activeDisplayRoles.value
  const next = current.includes(role)
    ? current.filter(r => r !== role)
    : [...current, role]
  return buildAtlasLocation({
    page: 1,
    display_roles: next.length ? next : undefined,
  })
}
</script>
