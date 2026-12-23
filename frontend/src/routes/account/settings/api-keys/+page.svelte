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

	let api_keys = $state([]);
	let loading = $state(true);

	onMount(async () => {
		const res = await fetch('/api/v1/users/api_keys');
		if (res.status === 200) api_keys = await res.json();
		loading = false;
	});

	const add_api_key = async () => {
		await fetch('/api/v1/users/api_keys', { method: 'POST' });
		const res = await fetch('/api/v1/users/api_keys');
		if (res.status === 200) api_keys = await res.json();
	};

	const delete_api_key = async (key: string) => {
		if (!confirm($t('design.confirm_key'))) return;
		await fetch(`/api/v1/users/api_keys?api_key=${key}`, { method: 'DELETE' });
		const res = await fetch('/api/v1/users/api_keys');
		if (res.status === 200) api_keys = await res.json();
	};
</script>

<svelte:head>
	<title>ClassQuiz - {$t('design.api_keys')}</title>
</svelte:head>

<SettingsShell>
	<div class="flex flex-wrap items-center justify-between gap-3">
		<h1 class="section-title">{$t('design.api_keys')}</h1>
		<button onclick={add_api_key} class="btn btn-secondary">{$t('design.add')}</button>
	</div>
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
