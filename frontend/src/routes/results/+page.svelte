<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import type { PageData } from './$types';
	import { getLocalization } from '$lib/i18n';
	import { DateTime } from 'luxon';

	const { t } = getLocalization();

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();

	const PAGE_SIZE = 30;
	let search_term = $state('');
	let visible_count = $state(PAGE_SIZE);

	const plain = (html: string) => (html ?? '').replace(/<[^>]*>/g, '');
	let matching = $derived.by(() => {
		const term = search_term.trim().toLowerCase();
		if (!term) return data.results;
		return data.results.filter((r) => `${plain(r.title)} ${r.note ?? ''}`.toLowerCase().includes(term));
	});

	// Nach "Diese Woche" und danach nach Monaten gruppiert
	let groups = $derived.by(() => {
		const week = DateTime.now().startOf('week');
		const result: { label: string; items: any[] }[] = [];
		for (const item of matching.slice(0, visible_count)) {
			const date = DateTime.fromISO(item.timestamp);
			const label =
				date >= week ? $t('design.this_week') : date.toLocaleString({ month: 'long', year: 'numeric' });
			if (result.at(-1)?.label !== label) result.push({ label, items: [] });
			result.at(-1).items.push(item);
		}
		return result;
	});
	const format_date = (timestamp: string) =>
		DateTime.fromISO(timestamp).toLocaleString({
			weekday: 'short',
			day: 'numeric',
			month: 'numeric',
			hour: '2-digit',
			minute: '2-digit'
		});
</script>

<svelte:head>
	<title>ClassQuiz - {$t('words.results')}</title>
</svelte:head>

<div class="page flex flex-col gap-7">
	<div class="flex flex-wrap items-end justify-between gap-4">
		<div>
			<h1 class="page-title">{$t('results_page.title')}</h1>
			{#if data.results.length > 0}
				<p class="text-secondary mt-1">{$t('design.percent_hint')}</p>
			{/if}
		</div>
		{#if data.results.length > 5}
			<input
				type="search"
				bind:value={search_term}
				placeholder={$t('design.search_results')}
				aria-label={$t('design.search_results')}
				class="input sm:max-w-xs"
			/>
		{/if}
	</div>
	{#if data.results.length === 0}
		<div class="card empty">
			<p class="text-lg">{$t('results_page.no_results_so_far')}</p>
			<a href="/dashboard" class="btn btn-primary">{$t('words.dashboard')}</a>
		</div>
	{:else}
		{#each groups as group (group.label)}
			<section class="flex flex-col gap-3">
				<h2 class="text-secondary font-sans text-base font-bold tracking-normal">{group.label}</h2>
				<ul class="card divide-line divide-y overflow-hidden p-0">
					{#each group.items as result (result.id)}
						<li>
							<a
								href="/results/{result.id}"
								class="hover:bg-surface-2 grid grid-cols-[1fr_auto] items-center gap-x-5 gap-y-1 px-4 py-3.5 transition sm:grid-cols-[1fr_11rem_4rem] sm:px-5"
							>
								<span class="line-clamp-2 text-lg leading-snug font-bold [overflow-wrap:anywhere]"
									>{@html result.title}</span
								>
								<span
									class="bg-surface-2 col-span-2 row-start-3 mt-1 h-2.5 overflow-hidden rounded-full sm:col-span-1 sm:col-start-2 sm:row-span-2 sm:row-start-1 sm:mt-0"
									aria-hidden="true"
								>
									<span
										class="block h-full rounded-full bg-[var(--success)]"
										style="width: {result.percent_right ?? 0}%"
									></span>
								</span>
								<strong
									class="col-start-2 row-start-1 text-right text-lg tabular-nums sm:col-start-3 sm:row-span-2"
									>{result.percent_right === null ? '–' : `${result.percent_right} %`}</strong
								>
								<span class="text-muted col-span-2 text-[0.9375rem] sm:col-span-1">
									{format_date(result.timestamp)}, {result.player_count}
									{$t('results_page.player_count')}{#if result.note}, {result.note}{/if}
								</span>
							</a>
						</li>
					{/each}
				</ul>
			</section>
		{:else}
			<p class="text-secondary">{$t('design.no_result_match')}</p>
		{/each}
		{#if matching.length > visible_count}
			<button
				type="button"
				class="btn btn-secondary self-center"
				onclick={() => (visible_count += PAGE_SIZE)}>{$t('design.load_more')}</button
			>
		{/if}
	{/if}
</div>
