<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { navbarVisible } from '$lib/stores.svelte.ts';
	navbarVisible.visible = true;
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();
	import SearchCard from '$lib/search-card.svelte';
	import type { PageData } from './$types';
	interface Props { data: PageData; }
	let { data }: Props = $props();
	let quizzes = $derived(data.results);
</script>

<svelte:head>
	<title>ClassQuiz - Erkunden</title>
</svelte:head>

<div class="page flex flex-col gap-7">
	<h1 class="page-title">{$t('design.explore')}</h1>
	{#if data.categories.length > 0}
		<nav class="flex flex-wrap gap-2" aria-label={$t('design.category')}>
			{#each [{ name: null }, ...data.categories] as c (c.name)}
				<a
					href={c.name ? `/explore?category=${encodeURIComponent(c.name)}` : '/explore'}
					aria-current={data.category === c.name ? 'page' : undefined}
					class="btn px-4 {data.category === c.name ? 'btn-ink' : 'btn-secondary'}"
					data-sveltekit-noscroll>{c.name ?? $t('design.filter_all')}</a
				>
			{/each}
		</nav>
	{/if}
	{#if quizzes.hits.length === 0}
		<div class="card empty">
			<p>{$t(data.category ? 'design.no_match' : 'design.no_public')}</p>
			<a href="/create" class="btn btn-primary">{$t('dashboard.create_quiz')}</a>
		</div>
	{:else}
		<div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
			{#each quizzes.hits as quiz (quiz.id)}
				<SearchCard {quiz} />
			{/each}
		</div>
	{/if}
</div>
