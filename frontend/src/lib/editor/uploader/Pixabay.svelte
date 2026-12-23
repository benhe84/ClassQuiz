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

	const PER_PAGE = 20;

	interface Found {
		totalHits: number;
		hits: { id: number; webformatURL: string; tags: string; user: string }[];
	}

	const { t } = getLocalization();

	let page = $state(1);
	let search_term = $state('');
	let saving = $state(false);
	let error = $state('');

	const messages: Record<number, string> = {
		409: 'design.pixabay_storage',
		423: 'design.pixabay_setup',
		424: 'design.pixabay_key',
		429: 'design.pixabay_limit'
	};

	const set_image = async (id: number) => {
		saving = true;
		error = '';
		try {
			const res = await fetch(`/api/v1/pixabay/save?id=${id}`, { method: 'POST' });
			if (!res.ok) {
				error = messages[res.status] ?? 'design.pixabay_save';
				return;
			}
			const storage_id = (await res.json()).id;
			if (selected_question === undefined) {
				data.cover_image = storage_id;
			} else if (selected_question === -1) {
				data.background_image = storage_id;
			} else {
				data.questions[selected_question].image = storage_id;
			}
			modalOpen = false;
		} catch {
			error = 'design.pixabay_save';
		} finally {
			saving = false;
		}
	};

	const fetch_data = async (): Promise<Found> => {
		error = '';
		const params = new URLSearchParams({
			page: String(page),
			query: search_term,
			lang: $t('design.uppy_locale')
		});
		const res = await fetch(`/api/v1/pixabay/images?${params}`).catch(() => undefined);
		if (!res?.ok) throw new Error(messages[res?.status ?? 0] ?? 'design.pixabay_error');
		return await res.json();
	};

	let fetched_data = $state.raw(fetch_data());
	const go = (to: number) => {
		page = to;
		fetched_data = fetch_data();
	};
	const search = () => go(1);
</script>

<!-- Kein eigenes Formular: Der Editor ist schon eines, und Formulare lassen sich nicht verschachteln -->
<div class="flex gap-2.5" role="search">
	<input
		class="input"
		type="search"
		maxlength="100"
		aria-label={$t('words.search')}
		placeholder={$t('words.search')}
		bind:value={search_term}
		onkeydown={(e) => {
			if (e.key !== 'Enter') return;
			e.preventDefault();
			search();
		}}
	/>
	<button type="button" class="btn btn-primary" onclick={search}>{$t('words.search')}</button>
</div>

{#if error}
	<p class="text-danger font-semibold" role="alert">{$t(error)}</p>
{/if}

{#await fetched_data}
	<Spinner />
{:then found}
	{#if saving}
		<Spinner />
	{:else if found.hits.length === 0}
		<p class="text-secondary py-6 text-center">{$t('design.pixabay_none')}</p>
	{:else}
		<div class="grid auto-rows-max grid-cols-2 gap-3 overflow-y-auto p-1 sm:grid-cols-3">
			{#each found.hits as image (image.id)}
				<button
					type="button"
					class="border-base hover:bg-surface-2 flex flex-col overflow-hidden rounded-xl border text-left transition"
					onclick={() => set_image(image.id)}
				>
					<img
						src={image.webformatURL}
						loading="lazy"
						alt={image.tags}
						class="bg-surface-2 h-32 w-full object-cover"
					/>
					<span class="text-secondary w-full truncate px-3 py-2 text-sm"
						>{$t('design.pixabay_by', { name: image.user })}</span
					>
				</button>
			{/each}
		</div>
		<div class="flex items-center justify-between gap-2.5">
			<button type="button" class="btn btn-secondary" disabled={page < 2} onclick={() => go(page - 1)}
				>{$t('uploader.previous_page')}</button
			>
			<a href="https://pixabay.com" target="_blank" rel="noopener" class="link">Pixabay</a>
			<button
				type="button"
				class="btn btn-secondary"
				disabled={page * PER_PAGE >= found.totalHits}
				onclick={() => go(page + 1)}>{$t('uploader.next_page')}</button
			>
		</div>
	{/if}
{:catch e}
	<p class="text-danger py-6 text-center font-semibold" role="alert">{$t(e.message)}</p>
{/await}
