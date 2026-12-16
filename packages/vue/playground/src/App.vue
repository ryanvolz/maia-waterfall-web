<script setup>
import { ref } from "vue";
import { WaterfallWithToolbar } from "maia-waterfall-vue";

const averagingCount = ref(1);
const centerFreqHz = ref(0);
const colormap = ref("turbo");
const maxDb = ref(3);
const minDb = ref(-40);
const numFreqSamples = ref(2048);
const numTimeSamples = ref(250);
const paused = ref(false);
const sampleRateHz = ref(10e6);
const spectrumRateHz = ref(null);
const spectrumUrl = ref(null);
const spectrumVisible = ref(false);
const waterfallVisible = ref(true);
</script>

<template>
    <main class="demo-page">
        <WaterfallWithToolbar v-model:averaging-count="averagingCount" v-model:center-freq-hz="centerFreqHz"
            v-model:colormap="colormap" v-model:max-db="maxDb" v-model:min-db="minDb"
            v-model:num-freq-samples="numFreqSamples" v-model:num-time-samples="numTimeSamples" v-model:paused="paused"
            v-model:sample-rate-hz="sampleRateHz" v-model:spectrum-rate-hz="spectrumRateHz"
            v-model:spectrum-url="spectrumUrl" v-model:spectrum-visible="spectrumVisible"
            v-model:waterfall-visible="waterfallVisible" />
    </main>
</template>
