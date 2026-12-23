<!--
SPDX-FileCopyrightText: 2026 benhe84
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import type { EditorData } from '../quiz_types';
	import Sidebar from '$lib/editor/sidebar.svelte';
	import AddNewQuestionPopup from '$lib/editor/AddNewQuestionPopup.svelte';
	import { getLocalization } from '$lib/i18n';
	import { fade, fly } from 'svelte/transition';
	const { t } = getLocalization();

	interface Props {
		data: EditorData;
		selected_question: number;
	}
	let { data = $bindable(), selected_question = $bindable() }: Props = $props();
	let list_open = $state(false);
	let add_open = $state(false);

	const go = (index: number) => {
		selected_question = index;
		window.scrollTo({ top: 0 });
	};
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && (list_open = false)} />

{#snippet arrow(path: string)}
	<svg
		class="h-5 w-5"
		fill="none"
		stroke="currentColor"
		stroke-width="2.5"
		stroke-linecap="round"
		stroke-linejoin="round"
		viewBox="0 0 24 24"
		aria-hidden="true"><path d={path} /></svg
	>
{/snippet}

<nav
	class="bg-surface border-base fixed inset-x-0 bottom-0 z-30 flex items-center gap-2 border-t px-3 pt-2.5 pb-[max(0.75rem,env(safe-area-inset-bottom))] lg:hidden"
	aria-label={$t('words.question', { count: 2 })}
>
	<button
		type="button"
		class="btn btn-secondary h-12 w-12 px-0"
		aria-label={$t('design.prev_question')}
		disabled={selected_question < 0}
		onclick={() => go(selected_question - 1)}>{@render arrow('M15 5l-7 7 7 7')}</button
	>
	<button
		type="button"
		class="btn btn-secondary min-h-12 min-w-0 flex-1"
		aria-expanded={list_open}
		onclick={() => (list_open = true)}
	>
		{selected_question < 0
			? $t('design.quiz_settings')
			: $t('design.question_of', { n: selected_question + 1, total: data.questions.length })}
	</button>
	<button
		type="button"
		class="btn btn-secondary h-12 w-12 px-0"
		aria-label={$t('design.next_question')}
		disabled={selected_question + 1 >= data.questions.length}
		onclick={() => go(selected_question + 1)}>{@render arrow('M9 5l7 7-7 7')}</button
	>
	<button
		type="button"
		class="btn btn-primary h-12 w-12 px-0"
		aria-label={$t('design.add_question')}
		onclick={() => (add_open = true)}>{@render arrow('M12 5v14M5 12h14')}</button
	>
</nav>

{#if list_open}
	<div class="fixed inset-0 z-50 flex flex-col justify-end lg:hidden">
		<button
			type="button"
			class="absolute inset-0 bg-[rgba(13,16,38,0.6)]"
			aria-label={$t('words.close')}
			transition:fade={{ duration: 120 }}
			onclick={() => (list_open = false)}
		></button>
		<div
			class="bg-surface relative flex max-h-[80dvh] flex-col gap-3 overflow-y-auto rounded-t-3xl p-4 pb-8"
			role="dialog"
			aria-modal="true"
			aria-label={$t('words.question', { count: 2 })}
			transition:fly={{ y: 300, duration: 180 }}
		>
			<div class="flex items-center justify-between">
				<h2 class="section-title">{$t('words.question', { count: 2 })}</h2>
				<button type="button" class="btn btn-soft" onclick={() => (list_open = false)}
					>{$t('words.finish')}</button
				>
			</div>
			<Sidebar bind:data bind:selected_question sheet />
		</div>
	</div>
{/if}

{#if add_open}
	<AddNewQuestionPopup bind:questions={data.questions} bind:open={add_open} bind:selected_question />
{/if}
