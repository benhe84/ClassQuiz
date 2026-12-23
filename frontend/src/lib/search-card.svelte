<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();
	import QuizCover from '$lib/components/QuizCover.svelte';
	let { quiz } = $props();
	// Die Suche hebt Treffer mit Tags hervor, hier steht aber reiner Text
	let category = $derived(quiz.category?.replace(/<\/?mark>/g, ''));
</script>

<a href="/view/{quiz.id}" class="card group flex h-full flex-col overflow-hidden p-0 transition hover:border-[var(--field)]">
	<QuizCover id={quiz.id} cover_image={quiz.cover_image} />
	<div class="flex flex-1 flex-col gap-1.5 p-5">
		<h2 class="font-sans text-lg leading-snug font-bold tracking-normal group-hover:underline">
			{@html quiz.title}
		</h2>
		{#if category}
			<p class="order-first"><span class="chip">{category}</span></p>
		{/if}
		{#if quiz.description}
			<p class="text-secondary line-clamp-2">{@html quiz.description}</p>
		{/if}
		<p class="text-muted mt-auto pt-3 text-[0.9375rem]">
			{quiz.imported_from_kahoot ? $t('explore_page.imported_by') : $t('explore_page.made_by')}
			<span class="text-secondary font-semibold">{@html quiz.user}</span>
		</p>
	</div>
</a>
