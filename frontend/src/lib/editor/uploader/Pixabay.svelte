<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { EditorData } from '$lib/quiz_types';
	import Spinner from '$lib/Spinner.svelte';
	import { getLocalization } from '$lib/i18n';

	interface Props {
		data: EditorData;
		selected_question: number;
		modalOpen: boolean;
	}

	let { data = $bindable(), selected_question, modalOpen = $bindable() }: Props = $props();

	let page = $state(1);
	let search_term = $state('');
	let loading = $state(false);

	const { t } = getLocalization();

	const set_image = async (id: string) => {
		loading = true;
		const res = await fetch(`/api/v1/pixabay/save?id=${id}`, {
			method: 'POST'
		});
		const json = await res.json();
		const storage_id = json.id;
		if (selected_question === undefined) {
			data.cover_image = storage_id;
		} else if (selected_question === -1) {
			data.background_image = storage_id;
		} else {
			data.questions[selected_question].image = storage_id;
		}
		modalOpen = false;
	};

	const fetch_data = async () => {
		const res = await fetch(`/api/v1/pixabay/images?page=${page}&query=${search_term}`);
		return await res.json();
	};

	let fetched_data = $state(fetch_data());
</script>

<form
	class="flex gap-2.5"
	onsubmit={(e) => {
		e.preventDefault();
		e.stopPropagation();
		page = 1;
		fetched_data = fetch_data();
	}}
>
	<input
		class="input"
		type="search"
		aria-label={$t('words.search')}
		placeholder={$t('uploader.search_english_only')}
		bind:value={search_term}
	/>
	<button type="submit" class="btn btn-primary">{$t('words.search')}</button>
</form>

{#await fetched_data}
	<Spinner />
{:then found}
	{#if loading}
		<Spinner />
	{:else}
		<div class="grid grid-cols-2 gap-3 overflow-y-auto p-1 sm:grid-cols-3">
			{#each found.hits as image}
				<button
					type="button"
					class="border-base hover:bg-surface-2 flex flex-col overflow-hidden rounded-xl border text-left transition"
					onclick={() => set_image(image.id)}
				>
					<img src={image.webformatURL} loading="lazy" alt={image.tags ?? ''} class="bg-surface-2 h-32 w-full object-cover" />
					
				</button>
			{/each}
		</div>
		<div class="flex items-center justify-between gap-2.5">
			<button
				type="button"
				class="btn btn-secondary"
				disabled={page < 2}
				onclick={() => {
					page -= 1;
					fetched_data = fetch_data();
				}}>{$t('uploader.previous_page')}</button
			>
			<a href="https://pixabay.com" target="_blank" rel="noopener" class="link">Pixabay</a>
			<button
				type="button"
				class="btn btn-secondary"
				onclick={() => {
					page += 1;
					fetched_data = fetch_data();
				}}>{$t('uploader.next_page')}</button
			>
		</div>
	{/if}
{/await}
