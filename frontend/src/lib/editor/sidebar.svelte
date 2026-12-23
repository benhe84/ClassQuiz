<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import type { EditorData, Question } from '../quiz_types';
	import { QuizQuestionType } from '$lib/quiz_types';
	import { getLocalization } from '$lib/i18n';
	import AddNewQuestionPopup from '$lib/editor/AddNewQuestionPopup.svelte';
	const { t } = getLocalization();

	interface Props {
		data: EditorData;
		selected_question?: any;
		/** Darstellung im aufklappbaren Bereich am Handy */
		sheet?: boolean;
	}
	let { data = $bindable(), selected_question = $bindable(-1), sheet = false }: Props = $props();
	let add_new_question_popup_open = $state(false);

	const empy_slide: Question = {
		type: QuizQuestionType.SLIDE,
		time: '120',
		question: 'Slide',
		image: undefined,
		answers: ''
	};

	const swapArrayElements = (arr, a: number, b: number) => {
		let _arr = [...arr];
		let temp = _arr[a];
		_arr[a] = _arr[b];
		_arr[b] = temp;
		return _arr;
	};

	const move = (index: number, by: -1 | 1) => {
		data.questions = swapArrayElements(data.questions, index, index + by);
		selected_question = index + by;
	};
	const plain = (html: string) => (html ?? '').replace(/<[^>]*>/g, '').replace(/&nbsp;/g, ' ').trim();
	const is_complete = (question: Question) => plain(question.question) !== '';
</script>

<aside
	class="{sheet
		? 'flex'
		: 'sticky top-[4.1rem] hidden max-h-[calc(100vh-4.1rem)] overflow-y-auto p-6 pr-2 lg:flex'} flex-col gap-1.5"
	aria-label={$t('words.question', { count: 2 })}
>
	<button
		type="button"
		aria-pressed={selected_question === -1}
		onclick={() => (selected_question = -1)}
		class="q-item"
		class:q-active={selected_question === -1}
	>
		<span class="flex-1">{$t('design.quiz_settings')}</span>
	</button>

	{#each data.questions as question, index}
		<div class="q-item p-0" class:q-active={index === selected_question}>
			<button
				type="button"
				aria-pressed={index === selected_question}
				onclick={() => (selected_question = index)}
				class="flex min-h-13 min-w-0 flex-1 items-center gap-3 py-2 pr-1 pl-3.5 text-left"
			>
				<span class="w-5 shrink-0 opacity-75">{index + 1}</span>
				<span class="line-clamp-2 min-w-0 flex-1" class:italic={!is_complete(question)}>
					{is_complete(question) ? plain(question.question) : $t('editor.no_title')}
				</span>
			</button>
			{#if index === selected_question && data.questions.length > 1}
				<span class="flex shrink-0 pr-1 {sheet ? '' : 'flex-col py-1'}">
					<button
						type="button"
						class="q-move"
						aria-label={$t('design.move_up')}
						disabled={index === 0}
						onclick={() => move(index, -1)}><svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15l7-7 7 7" /></svg></button
					>
					<button
						type="button"
						class="q-move"
						aria-label={$t('design.move_down')}
						disabled={index + 1 === data.questions.length}
						onclick={() => move(index, 1)}><svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M19 9l-7 7-7-7" /></svg></button
					>
				</span>
			{/if}
		</div>
	{/each}

	<div class="mt-2 flex shrink-0 gap-2">
		<button
			type="button"
			onclick={() => (add_new_question_popup_open = true)}
			class="border-field text-primary hover:bg-surface-2 min-h-13 flex-1 rounded-xl border-2 border-dashed px-4 font-bold whitespace-nowrap transition"
		>
			+ {$t('words.question')}
		</button>
		<button
			type="button"
			onclick={() => {
				data.questions = [...data.questions, { ...empy_slide }];
				selected_question = data.questions.length - 1;
			}}
			class="border-field text-primary hover:bg-surface-2 min-h-13 flex-1 rounded-xl border-2 border-dashed px-4 font-bold whitespace-nowrap transition"
		>
			+ {$t('words.slide')}
		</button>
	</div>
</aside>

{#if add_new_question_popup_open}
	<AddNewQuestionPopup
		bind:questions={data.questions}
		bind:open={add_new_question_popup_open}
		bind:selected_question
	/>
{/if}

<style>
	.q-item {
		display: flex;
		min-height: 3.25rem;
		width: 100%;
		flex-shrink: 0;
		align-items: center;
		border-radius: 0.75rem;
		text-align: left;
		font-weight: 600;
		color: var(--text-secondary);
	}
	button.q-item {
		padding: 0.5rem 0.875rem;
	}
	.q-item:hover {
		background-color: var(--surface-2);
	}
	.q-active,
	.q-active:hover {
		background-color: var(--ink);
		color: #ffffff;
	}
	:global(.dark) .q-active,
	:global(.dark) .q-active:hover {
		background-color: #ffffff;
		color: #14183a;
	}
	.q-move {
		display: grid;
		height: 2rem;
		width: 2.25rem;
		place-items: center;
		border-radius: 0.375rem;
	}
	.q-move:hover:not(:disabled) {
		background-color: color-mix(in srgb, currentColor 20%, transparent);
	}
	.q-move:disabled {
		opacity: 0.3;
	}
</style>
