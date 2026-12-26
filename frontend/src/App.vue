<template>
	<div class="flex h-screen bg-parchment text-ink">
		<aside class="w-56 border-r border-[#E4DDD2] bg-ink text-parchment flex flex-col">
			<div class="p-4 border-b border-white/10">
				<p class="font-display tracking-[0.18em] text-lg">ASCRA</p>
				<p class="text-[10px] uppercase tracking-[0.28em] text-ember mt-1">Theme Studio</p>
			</div>
			<nav class="flex-1 p-2 space-y-1">
				<button
					v-for="item in nav"
					:key="item.id"
					class="w-full text-left px-3 py-2 rounded-lg text-sm"
					:class="tab === item.id ? 'bg-ember text-white' : 'hover:bg-white/10'"
					@click="tab = item.id"
				>
					{{ item.label }}
				</button>
			</nav>
			<div class="p-3 border-t border-white/10 text-xs opacity-70">
				Quiet ink. A single ember.
			</div>
		</aside>

		<main class="flex-1 overflow-auto p-6">
			<header class="flex items-center justify-between mb-6">
				<div>
					<h1 class="font-display text-3xl">{{ currentTitle }}</h1>
					<p class="text-sm text-[#6B6F7C] mt-1">Live tokens from Ascra Theme Settings.</p>
				</div>
				<div class="flex gap-2">
					<Button @click="reload">Reload</Button>
					<Button
						variant="solid"
						class="!bg-ember !text-white hover:!bg-[#A84B1C]"
						:loading="resetting"
						@click="reset"
					>
						Reset defaults
					</Button>
				</div>
			</header>

			<div v-if="theme.loading" class="space-y-3">
				<div v-for="i in 4" :key="i" class="h-24 rounded-xl bg-white/70 animate-pulse" />
			</div>

			<div v-else-if="theme.error" class="bg-white border border-[#E4DDD2] rounded-xl p-8 text-center">
				<p class="font-medium">Could not load theme tokens.</p>
				<p class="text-sm text-[#6B6F7C] mt-2">Sign in to Desk, then open Theme Studio again.</p>
			</div>

			<template v-else>
				<section v-if="tab === 'tokens'" class="grid grid-cols-2 md:grid-cols-4 gap-4">
					<div
						v-for="(value, key) in tokens"
						:key="key"
						class="bg-surface border border-[#E4DDD2] rounded-xl overflow-hidden"
					>
						<div class="h-16" :style="{ background: value }" />
						<div class="p-3">
							<p class="text-xs uppercase tracking-wide text-[#6B6F7C]">{{ key }}</p>
							<code class="text-sm">{{ value }}</code>
						</div>
					</div>
				</section>

				<section v-else class="grid lg:grid-cols-5 gap-4 min-h-[480px]">
					<div class="lg:col-span-1 rounded-xl p-4 text-parchment" :style="{ background: tokens.ink || '#1B2436' }">
						<p class="tracking-[0.2em] text-sm mb-6">{{ payload.app_title || "Ascra" }}</p>
						<div
							class="rounded-lg px-3 py-2 text-sm mb-2"
							:style="{ background: tokens.accent || '#C45C26' }"
						>
							Workspace
						</div>
						<div class="px-3 py-2 text-sm opacity-80">Accounting</div>
						<div class="px-3 py-2 text-sm opacity-80">CRM</div>
					</div>
					<div class="lg:col-span-4 rounded-xl border border-[#E4DDD2] bg-[#FFFCF7] p-5">
						<div class="flex justify-between items-center mb-4">
							<div>
								<p class="font-medium">Sales Invoice</p>
								<p class="text-sm text-[#6B6F7C]">Preview of desk chrome</p>
							</div>
							<Badge :theme="'orange'">Draft</Badge>
						</div>
						<div class="grid md:grid-cols-2 gap-4">
							<FormControl label="Customer" model-value="Acme Trading" />
							<FormControl label="Posting Date" type="date" model-value="2026-09-01" />
						</div>
						<div class="mt-6 flex justify-end gap-2">
							<Button>Cancel</Button>
							<Button variant="solid" class="!bg-ember !text-white hover:!bg-[#A84B1C]">Save</Button>
						</div>
					</div>
				</section>
			</template>
		</main>
	</div>
</template>

<script setup>
import { computed, ref } from "vue";
import { Badge, Button, FormControl, createResource } from "frappe-ui";

const tab = ref("tokens");
const nav = [
	{ id: "tokens", label: "Tokens" },
	{ id: "preview", label: "Desk preview" },
];
const resetting = ref(false);

const theme = createResource({
	url: "ascra_theme.api.get_theme",
	auto: true,
	cache: "ascra-theme-studio",
});

const payload = computed(() => theme.data?.data || {});
const tokens = computed(() => payload.value.tokens || {});
const currentTitle = computed(() => (tab.value === "tokens" ? "Color tokens" : "Desk preview"));

function reload() {
	theme.reload();
}

async function reset() {
	resetting.value = true;
	try {
		await createResource({ url: "ascra_theme.api.reset_theme" }).submit();
		await theme.reload();
	} finally {
		resetting.value = false;
	}
}
</script>
