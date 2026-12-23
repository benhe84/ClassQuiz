<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();
	import SearchCard from '$lib/search-card.svelte';
	import { onMount } from 'svelte';

	let search_term = $state('');
	let resp_data = $state(null);

	const submit = async () => {
		const res = await fetch('/api/v1/search/', {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify({
				q: search_term,
				attributesToHighlight: ['*']
			})
		});
		if (res.status === 200) {
			let resp_data_temp: string = await res.text();
			resp_data_temp = resp_data_temp.replaceAll('<em>', '<mark>');
			resp_data_temp = resp_data_temp.replaceAll('</em>', '</mark>');
			resp_data = JSON.parse(resp_data_temp);
			const url = new URLSearchParams(window.location.search);
			url.set('q', search_term);
			history.pushState(null, null, '?' + url.toString());
		} else {
			console.error('Error!', res.status);
		}
	};

	onMount(() => {
		const url = new URLSearchParams(window.location.search);
		search_term = url.get('q') ?? '';
		submit();
	});
</script>

<svelte:head>
	<title>ClassQuiz - Search</title>
</svelte:head>

<div class="page flex flex-col gap-7">
	<h1 class="page-title">{$t('words.search')}</h1>

	<form
		class="flex max-w-xl gap-2.5"
		onsubmit={(e: Event) => {
			e.preventDefault();
			submit();
		}}
	>
		<input
			type="search"
			class="input"
			placeholder={$t('search_page.at_least_3_characters')}
			aria-label={$t('words.search')}
			bind:value={search_term}
		/>
		<button class="btn btn-primary" disabled={search_term.length <= 2} type="submit">
			{$t('words.search')}
		</button>
	</form>

	{#if resp_data}
		{#if resp_data.hits.length !== 0}
			<div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
				{#each resp_data.hits as quiz}
					<SearchCard quiz={{ ...quiz, ...quiz._formatted }} />
				{/each}
			</div>
		{:else}
			<div class="card text-secondary flex max-w-xl flex-col gap-3">
				<p class="text-lg font-bold">{$t('search_page.nothing_here')}</p>
				<p>
					{$t('search_page.not_found_intro')}
					<a
						class="link"
						href="https://create.kahoot.it/search?query={search_term}&tags=test&filter=filter%3D1"
						target="_blank"
						rel="noopener">Kahoot!</a
					>
					{$t('search_page.not_found_and')}
					<a href="/import" class="link">{$t('search_page.not_found_import')}</a>
					{$t('search_page.not_found_outro')}
				</p>
			</div>
		{/if}
	{/if}
</div>
