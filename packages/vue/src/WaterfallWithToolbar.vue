<script setup>
import { useQuasar } from "quasar";
import { computed, ref, useTemplateRef, watch } from "vue";

import Waterfall from "./Waterfall.vue";
import WaterfallConfigDialog from "./WaterfallConfigDialog.vue";

const $q = useQuasar();

const autoscaleHistoryCapacity = defineModel("autoscaleHistoryCapacity", { type: Number });
const averagingCount = defineModel("averagingCount", { type: Number });
const centerFreqHz = defineModel("centerFreqHz", { type: Number });
const colormap = defineModel("colormap", { type: String });
const maxDb = defineModel("maxDb", { type: Number });
const minDb = defineModel("minDb", { type: Number });
const paused = defineModel("paused", { type: Boolean, default: false });
const numFreqSamples = defineModel("numFreqSamples", { type: Number, required: true });
// numSubchannels should not be set by the parent as a prop, just a convenience to define local ref and emit
const numSubchannels = defineModel("numSubchannels", { type: Number, default: 1 });
const numTimeSamples = defineModel("numTimeSamples", { type: Number, required: true });
const rangeMaxDb = defineModel("rangeMaxDb", { type: Number, default: 10 });
const rangeMinDb = defineModel("rangeMinDb", { type: Number, default: -150 });
const sampleRateHz = defineModel("sampleRateHz", { type: Number });
// spectrumConnected should not be set by the parent as a prop, just a convenience to define local ref and emit
const spectrumConnected = defineModel("spectrumConnected", { type: Boolean, default: false });
const spectrumRateHz = defineModel("spectrumRateHz", { type: [Number, null] });
const spectrumUrl = defineModel("spectrumUrl", { type: String, default: null });
const spectrumVisible = defineModel("spectrumVisible", { type: Boolean });
const subchannelIdx = defineModel("subchannelIdx", { type: Number, default: 0 });
const toolbarVisible = defineModel("toolbarVisible", { type: Boolean, default: true });
const waterfallVisible = defineModel("waterfallVisible", { type: Boolean });

// Update waterfall configuration from session storage if available
if ($q.sessionStorage.hasItem("rangeMaxDb")) {
    rangeMaxDb.value = $q.sessionStorage.getItem("rangeMaxDb");
}
if ($q.sessionStorage.hasItem("rangeMinDb")) {
    rangeMinDb.value = $q.sessionStorage.getItem("rangeMinDb");
}
if ($q.sessionStorage.hasItem("toolbarVisible")) {
    toolbarVisible.value = $q.sessionStorage.getItem("toolbarVisible");
}

// Persist waterfall configuration to session storage when it changes
watch(rangeMaxDb, (newVal) => $q.sessionStorage.setItem("rangeMaxDb", newVal));
watch(rangeMinDb, (newVal) => $q.sessionStorage.setItem("rangeMinDb", newVal));
watch(toolbarVisible, (newVal) => $q.sessionStorage.setItem("toolbarVisible", newVal));

const averagingCountNonlinear = computed({
    get() {
        return Math.pow(averagingCount.value, 1 / 3)
    },
    set(newVal) {
        averagingCount.value = Math.round(Math.pow(newVal, 3));
    }
})

const colormapOptions = [
    { label: "Turbo", value: "turbo" },
    { label: "Viridis", value: "viridis" },
    { label: "Inferno", value: "inferno" },
]

const updateRangeDb = (event) => {
    if (maxDb.value !== event.max) {
        maxDb.value = event.max;
    }
    if (minDb.value !== event.min) {
        minDb.value = event.min;
    }
}

const openConfigDialog = () => {
    $q.dialog({
        component: WaterfallConfigDialog,
        componentProps: {
            autoscaleHistoryCapacity: autoscaleHistoryCapacity.value,
            numFreqSamples: numFreqSamples.value,
            numTimeSamples: numTimeSamples.value,
            rangeMaxDb: rangeMaxDb.value,
            rangeMinDb: rangeMinDb.value,
        },
    }).onOk((config) => {
        autoscaleHistoryCapacity.value = config.autoscaleHistoryCapacity;
        numFreqSamples.value = config.numFreqSamples;
        numTimeSamples.value = config.numTimeSamples;
        rangeMaxDb.value = config.rangeMaxDb;
        rangeMinDb.value = config.rangeMinDb;
    });
}

const waterfallRefreshCounter = ref(0);
const forceRerender = () => {
    waterfallRefreshCounter.value += 1;
}
watch(numFreqSamples, forceRerender, { flush: "post" });
watch(numTimeSamples, forceRerender, { flush: "post" });

const waterfallRef = useTemplateRef("waterfall");

const spectrumUrlDraft = ref(spectrumUrl.value);
const spectrumUrlHistory = $q.localStorage.useStorage("spectrumUrlHistory", {
    default: () => [spectrumUrl.value]
});
const spectrumUrlVisible = $q.sessionStorage.useStorage("spectrumUrlVisible", {
    default: () => false
});
watch(spectrumUrl, (newVal) => spectrumUrlDraft.value = newVal)
watch(spectrumUrl, (newVal) => {
    if (newVal !== "" && !spectrumUrlHistory.value.includes(newVal)) {
        spectrumUrlHistory.value.push(newVal);
    }
})

const spectrumUrlError = computed(() => {
    const url = spectrumUrlDraft.value?.trim();
    if (url === "") return "";
    if (/^wss?:\/\/\S+$/.test(url)) return "";
    if (/^mqtts?:\/\/[^/\s]+\/.+$/.test(url)) return "";
    if (/^mqtts?:\/\//.test(url)) {
        return "An MQTT URL needs a topic after the host, e.g. mqtt://host:port/topic";
    }
    return "Must start with ws://, wss://, mqtt:// or mqtts://";
});

const isValidSpectrumUrl = computed(() => {
    if (spectrumUrlError.value) return false;
    return true;
})

function onSpectrumUrlInputEnter() {
    if (spectrumUrlDraft.value === null) {
        spectrumUrl.value = "";
    }
    else if (isValidSpectrumUrl.value) {
        spectrumUrl.value = spectrumUrlDraft.value;
    }
    else {
        spectrumUrlDraft.value = spectrumUrl.value;
    }
}

const put_spectrum = (args) => {
    return waterfallRef.value?.put_spectrum(args);
}

const autoscale_colormap = () => {
    waterfallRef.value?.autoscale_colormap();
}

defineExpose({ autoscale_colormap, put_spectrum });
</script>

<template>
    <div class="column fit no-wrap no-scroll">
        <div class="col relative-position column no-wrap waterfall-pane">
            <Waterfall ref="waterfall" :key="waterfallRefreshCounter" class="fit col"
                v-model:autoscale-history-capacity="autoscaleHistoryCapacity" v-model:averaging-count="averagingCount"
                v-model:center-freq-hz="centerFreqHz" v-model:colormap="colormap" v-model:max-db="maxDb"
                v-model:min-db="minDb" v-model:paused="paused" v-model:num-freq-samples="numFreqSamples"
                v-model:num-subchannels="numSubchannels" v-model:num-time-samples="numTimeSamples"
                v-model:sample-rate-hz="sampleRateHz" v-model:spectrum-connected="spectrumConnected"
                v-model:spectrum-rate-hz="spectrumRateHz" v-model:spectrum-visible="spectrumVisible"
                v-model:spectrum-url="spectrumUrl" v-model:subchannel-idx="subchannelIdx"
                v-model:waterfall-visible="waterfallVisible" />

            <q-btn class="toolbar-toggle" unelevated :aria-expanded="toolbarVisible" aria-controls="waterfall-toolbar"
                :aria-label="toolbarVisible ? 'Hide toolbar' : 'Show toolbar'"
                :title="toolbarVisible ? 'Hide toolbar' : 'Show toolbar'" @click="toolbarVisible = !toolbarVisible">
                <q-icon class="absolute-center" :name="toolbarVisible ? 'arrow_drop_down' : 'arrow_drop_up'"
                    size="sm" />
            </q-btn>
        </div>

        <div id="waterfall-toolbar" v-show="toolbarVisible"
            class="col-auto row q-gutter-x-xs justify-center items-start">
            <slot name="before"></slot>
            <q-btn class="col-auto self-center" :icon="spectrumConnected ? 'link' : 'link_off'"
                :color="spectrumConnected ? 'primary' : undefined" flat dense aria-label="Toggle spectrum URL entry"
                :title="(spectrumConnected ? `(Connected to ${spectrumUrl})\n` : '(Disconnected)\n') + 'Toggle spectrum URL entry'"
                @click="spectrumUrlVisible = !spectrumUrlVisible" />
            <datalist id="prior-spectrum-urls">
                <option v-for="item in spectrumUrlHistory">{{ item }}</option>
            </datalist>
            <q-input class="col self-center no-padding q-mr-xs" style="min-width: 14em; max-width: 22em"
                v-model="spectrumUrlDraft" type="url" list="prior-spectrum-urls" :title="spectrumUrlError" dense
                clearable :outlined="spectrumUrlDraft != spectrumUrl"
                :placeholder="spectrumUrl ? spectrumUrl : 'ws://host:port/path or mqtt://host:port/topic'"
                label="Spectrum URL" :color="isValidSpectrumUrl ? 'positive' : 'negative'"
                @clear="spectrumUrlDraft = ''" @keydown.enter.prevent="onSpectrumUrlInputEnter"
                v-show="spectrumUrlVisible">
            </q-input>
            <q-input class="col-auto q-mr-sm" style="width: 4em" v-model.number.lazy="subchannelIdx" type="number"
                label="Subchannel" :min="0" :max="numSubchannels - 1" stack-label dense borderless
                v-show="numSubchannels != 1" />
            <q-checkbox class="col-auto self-center no-margin" v-model="paused" dense color="primary" size="xl"
                :true-value="false" :false-value="true" checked-icon="pause" unchecked-icon="play_arrow"
                aria-label="Pause or resume waterfall display" title="Pause or resume waterfall display" />
            <q-checkbox class="col-auto self-center no-margin" v-model="waterfallVisible" dense size="xl"
                checked-icon="water" unchecked-icon="water" aria-label="Toggle waterfall visibility"
                title="Toggle waterfall visibility" />
            <q-checkbox class="col-auto self-center" v-model="spectrumVisible" :label="none" dense size="xl"
                checked-icon="show_chart" unchecked-icon="show_chart" aria-label="Toggle spectrum visibility"
                title="Toggle spectrum visibility" />
            <q-select class="col-auto self-center q-ml-sm" style="min-width: 7em" v-model="colormap"
                :options="colormapOptions" label="Colormap" title="Colormap" emit-value map-options stack-label dense
                options-dense borderless />
            <q-btn class="col-auto self-center q-ml-none" icon="contrast" color="primary" flat dense
                aria-label="Autoscale colormap limits" title="Autoscale colormap limits" @click="autoscale_colormap" />
            <q-field class="col self-center q-mr-xs" style="min-width: 18em; max-width: 40em"
                label="Colormap limits [dB]" title="Colormap limits [dB]" stack-label borderless dense>
                <template #before>
                    <q-input class="col-auto self-center" v-model.number.lazy="minDb" type="number" label="Min"
                        :min="rangeMinDb" :max="maxDb" stack-label dense borderless />
                </template>
                <template #control>
                    <q-range class="self-center" :model-value="{ min: minDb, max: maxDb }"
                        @update:model-value="updateRangeDb" :min="rangeMinDb" :max="rangeMaxDb" :step="1" snap
                        :markers="10" drag-range dense />
                </template>
                <template #after>
                    <q-input class="col-auto self-center" v-model.number.lazy="maxDb" type="number" label="Max"
                        :min="minDb" :max="rangeMaxDb" stack-label dense borderless />
                </template>
            </q-field>
            <q-field class="col self-center q-mr-xs" style="min-width: 12em; max-width: 24em" label="Averaging count"
                title="Averaging count" stack-label borderless dense>
                <template #control>
                    <q-slider class="self-center q-ml-sm" v-model.number.lazy="averagingCountNonlinear" :min="1"
                        :max="Math.pow(10000, 1 / 3)" :step="Math.pow(10000, 1 / 3) - Math.pow(10000 - 1, 1 / 3)"
                        :label-value="averagingCount" dense />
                </template>
                <template #after>
                    <q-input class="col-auto self-center" v-model.number.lazy="averagingCount" type="number"
                        label="# spectra" :min="1" :max="10000" stack-label dense borderless />
                </template>
            </q-field>
            <q-btn class="col-auto self-center" icon="settings" color="primary" flat dense
                aria-label="Configure waterfall" title="Configure waterfall" @click="openConfigDialog" />
            <slot></slot>
            <slot name="after"></slot>
        </div>
    </div>
</template>

<style lang="scss">
.q-field--outlined .q-field__control {
    padding: 0px;
}
.waterfall-pane {
    min-height: 0px;
}

.toolbar-toggle {
    position: absolute;
    inset-inline-start: 50%;
    inset-block-end: 0;
    transform: translate(-50%, 50%);
    z-index: $z-fab;
    min-width: 100px;
    min-height: 14px;
    padding: 0px;
}

.body--light .toolbar-toggle {
    background-color: Canvas;
    color: rgba(0, 0, 0, .54);
}

.body--dark .toolbar-toggle {
    background-color: $dark-page;
    color: rgba(255, 255, 255, .7);
}
</style>
