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
	const quizzes = data.results;
</script>

<svelte:head>
	<title>ClassQuiz - Erkunden</title>
</svelte:head>

<div class="page flex flex-col gap-7">
	<h1 class="page-title">{$t('design.explore')}</h1>
	{#if quizzes.hits.length === 0}
		<div class="card empty">
			<p>{$t('design.no_public')}</p>
			<a href="/create" class="btn btn-primary">{$t('dashboard.create_quiz')}</a>
		</div>
	{:else}
		<div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
			{#each quizzes.hits as quiz}
				<SearchCard {quiz} />
			{/each}
		</div>
	{/if}
</div>
