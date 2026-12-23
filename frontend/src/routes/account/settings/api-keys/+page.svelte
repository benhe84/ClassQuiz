<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import Spinner from '$lib/Spinner.svelte';
	import SettingsShell from '$lib/components/SettingsShell.svelte';
	import { onMount } from 'svelte';
	const { t } = getLocalization();

	let api_keys: { key: string }[] = $state([]);
	let loading = $state(true);

	let busy = $state(false);
	let error = $state(false);

	// Führt die Änderung aus und lädt danach die Liste neu
	const run = async (url?: string, method?: string) => {
		busy = true;
		error = false;
		try {
			if (url && !(await fetch(url, { method })).ok) throw new Error();
			const res = await fetch('/api/v1/users/api_keys');
			if (!res.ok) throw new Error();
			api_keys = await res.json();
		} catch {
			error = true;
		} finally {
			busy = false;
			loading = false;
		}
	};

	onMount(() => run());

	const add_api_key = () => run('/api/v1/users/api_keys', 'POST');

	const delete_api_key = async (key: string) => {
		if (!confirm($t('design.confirm_key'))) return;
		await run(`/api/v1/users/api_keys?api_key=${key}`, 'DELETE');
	};
</script>

<svelte:head>
	<title>ClassQuiz - {$t('design.api_keys')}</title>
</svelte:head>

<SettingsShell>
	<div class="flex flex-wrap items-center justify-between gap-3">
		<h1 class="section-title">{$t('design.api_keys')}</h1>
		<button onclick={add_api_key} disabled={busy} class="btn btn-secondary"
			>{$t('design.new_key')}</button
		>
	</div>
	<p class="text-secondary">{$t('design.keys_hint')}</p>
	{#if error}
		<p class="text-danger font-semibold" role="alert">{$t('design.keys_error')}</p>
	{/if}
	{#if loading}
		<Spinner />
	{:else}
		{#if api_keys.length > 0}
			<ul class="card divide-line divide-y p-0">
				{#each api_keys as key}
					<li class="flex items-center justify-between gap-4 px-5 py-3">
						<code class="min-w-0 text-[0.9375rem] break-all">{key.key}</code>
						<button onclick={() => delete_api_key(key.key)} class="btn btn-danger">
							{$t('words.delete')}
						</button>
					</li>
				{/each}
			</ul>
		{:else}
			<p class="text-secondary">{$t('design.no_keys')}</p>
		{/if}
	{/if}
</SettingsShell>
