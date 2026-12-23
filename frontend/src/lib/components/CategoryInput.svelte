<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { onMount } from 'svelte';
	import { getLocalization } from '$lib/i18n';

	interface Props {
		id: string;
		value?: string | null;
	}
	let { id, value = $bindable() }: Props = $props();
	const { t } = getLocalization();

	let used: string[] = $state([]);

	// Eigene Kategorien zuerst, dann öffentliche, dann die üblichen Fächer
	let suggestions = $derived([...new Set([...used, ...$t('design.subjects').split(', ')])]);

	onMount(async () => {
		const res = await fetch('/api/v1/quiz/categories').catch(() => undefined);
		if (!res?.ok) return;
		const { own, public: shared } = await res.json();
		used = [...own, ...shared].map((c: { name: string }) => c.name);
	});
</script>

<input
	{id}
	class="input"
	list="{id}-list"
	maxlength="40"
	autocomplete="off"
	placeholder={$t('design.no_category')}
	aria-describedby="{id}-hint"
	bind:value={() => value ?? '', (v) => (value = v)}
	onkeydown={(e) => {
		// Enter würde sonst im Editor das ganze Quiz speichern
		if (e.key === 'Enter' && !e.currentTarget.form?.hasAttribute('data-submit')) e.preventDefault();
	}}
/>
<datalist id="{id}-list">
	{#each suggestions as name (name)}
		<option value={name}></option>
	{/each}
</datalist>
<p id="{id}-hint" class="text-secondary mt-2 text-[0.9375rem]">{$t('design.category_hint')}</p>
