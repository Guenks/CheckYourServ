<script setup>
import DirectCheck from "@/components/DirectCheck.vue"
import UserStatus from "@/components/User/UserStatus.vue"
import MyServers from "@/components/MyServers.vue"
import { useAuth } from "@/composables/useAuth.js"

const { loggedIn } = useAuth()
</script>

<template>
  <main class="page">
    <header class="header">
      <h1>CheckYourServ</h1>
      <UserStatus class="header-user" />
    </header>

    <MyServers v-if="loggedIn" />
    <DirectCheck v-else />
  </main>
</template>

<style scoped>
.header {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center; /* title stays centered */
  min-height: 3rem;
  margin-bottom: 1rem;
}

.header h1 {
  margin: 0;
}

.header-user {
  position: absolute;
  right: 0;
  top: 50%;
  transform: translateY(-50%);
}

@media (max-width: 700px) {
  .header {
    flex-direction: column;
    gap: 0.5rem;
  }

  .header-user {
    position: static;
    transform: none;
  }
}
</style>
