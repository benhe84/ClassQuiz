<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import type { QuizData } from '$lib/quiz_types';
	import { onMount } from 'svelte';
	import { fade } from 'svelte/transition';
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();

	export let quiz: QuizData | undefined = undefined;

	const on_parent_click = (e: Event) => {
		if (e.target === e.currentTarget) quiz = undefined;
	};

	onMount(() => {
		document.body.addEventListener('keydown', (key) => {
			if (key.code === 'Escape') quiz = undefined;
		});
	});
</script>

{#if quiz}
	<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
	<div class="modal-backdrop" onclick={on_parent_click} transition:fade={{ duration: 150 }}>
		<div class="modal flex flex-col gap-6" role="dialog" aria-modal="true">
			<div class="flex items-center justify-between gap-4">
				<h1 class="section-title">{$t('words.analytics')}</h1>
				<button type="button" onclick={() => (quiz = undefined)} class="icon-btn -mr-2" aria-label={$t('words.close')}>
				<svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 18L18 6M6 6l12 12" /></svg>
			</button>
			</div>
			<dl class="grid grid-cols-2 gap-6 sm:grid-cols-4">
				<div>
					<dd class="font-display text-4xl font-extrabold">{quiz.plays ?? 0}</dd>
					<dt class="text-secondary">{$t('words.play', { count: 2 })}</dt>
				</div>
				<div>
					<dd class="font-display text-4xl font-extrabold">{quiz.views ?? 0}</dd>
					<dt class="text-secondary">{$t('words.view', { count: 2 })}</dt>
				</div>
				<div>
					<dd class="font-display text-4xl font-extrabold">{quiz.likes ?? 0}</dd>
					<dt class="text-secondary">{$t('words.like', { count: 2 })}</dt>
				</div>
				<div>
					<dd class="font-display text-4xl font-extrabold">{quiz.dislikes ?? 0}</dd>
					<dt class="text-secondary">{$t('words.dislike', { count: 2 })}</dt>
				</div>
			</dl>
			<p class="text-secondary">{$t('dashboard.info_analytics')}</p>
		</div>
	</div>
{/if}
