<template>
  <div>
    <input :value="modelValue" @input="$emit('update:modelValue', $event.target.value)"
      placeholder="Type your answer here..." class="input text-lg" />
  </div>
</template>

<script setup>
defineProps({ question: Object, modelValue: String })
defineEmits(['update:modelValue'])
</script>
