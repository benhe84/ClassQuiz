<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { run } from 'svelte/legacy';

	import type { Answer, EditorData } from '../quiz_types';
	import { QuizQuestionType } from '../quiz_types';
	import { getLocalization } from '$lib/i18n';
	import { answer_colors, answer_style } from '$lib/answer_style';
	import AnswerShape from '$lib/components/AnswerShape.svelte';

	const { t } = getLocalization();


	interface Props {
		selected_question: number;
		check_choice?: boolean;
		data: EditorData;
	}

	let { selected_question, check_choice = false, data = $bindable() }: Props = $props();
	if (!Array.isArray(data.questions[selected_question].answers)) {
		data.questions[selected_question].answers = [];
	}
	const save_colors = (data_local: EditorData) => {
		if (selected_question === 0) {
			for (let i = 0; i < data_local.questions[selected_question].answers.length; i++) {
				localStorage.setItem(
					`quiz_color:${i}:${data_local.title}`,
					data_local.questions[selected_question].answers[i].color
				);
			}
		}
	};

	const get_empty_answer = (i: number): Answer => {
		return {
			answer: '',
			color: answer_colors[i],
			right: false
		};
	};
	run(() => {
		save_colors(data);
	});
	data.questions[selected_question].type =
		check_choice === true ? QuizQuestionType.CHECK : QuizQuestionType.ABCD;
	const set_colors_if_unset = () => {
		for (let i = 0; i < data.questions[selected_question].answers.length; i++) {
			if (!data.questions[selected_question].answers[i].color) {
				data.questions[selected_question].answers[i].color = answer_colors[i];
			}
		}
	};
	run(() => {
		set_colors_if_unset();
		data;
		selected_question;
	});

	const add_answer = () => {
		data.questions[selected_question].answers = [
			...data.questions[selected_question].answers,
			get_empty_answer(data.questions[selected_question].answers.length)
		];
	};
</script>

<p class="text-secondary -mt-1.5 mb-3">{$t('design.mark_right')}</p>
<div class="grid gap-3 sm:grid-cols-2">
	{#if Array.isArray(data.questions[selected_question].answers)}
		{#each data.questions[selected_question].answers as answer, index}
			<div class="border-field bg-surface flex flex-col overflow-hidden rounded-2xl border-2" class:answer-right={answer.right}>
				<div class="flex">
					<label
						class="relative grid w-12 shrink-0 sm:w-14 cursor-pointer place-items-center"
						style={answer_style(answer.color, index)}
						title={$t('design.change_color')}
					>
						<AnswerShape {index} />
						<input
							type="color"
							class="absolute inset-0 h-full w-full cursor-pointer opacity-0"
							aria-label={$t('design.change_color')}
							bind:value={answer.color}
							oncontextmenu={(e) => {
								e.preventDefault();
								answer.color = answer_colors[index];
							}}
						/>
					</label>
					<textarea
						bind:value={answer.answer}
						rows="1"
						class="field-sizing-content min-h-14 min-w-0 flex-1 resize-none bg-transparent px-3 py-3.5 text-lg leading-snug font-semibold outline-offset-[-3px] sm:px-4"
						aria-label="{$t('words.answer')} {index + 1}"
						placeholder={$t('editor.enter_answer')}
						onkeydown={(e) => e.key === 'Enter' && e.preventDefault()}
					></textarea>
					<label
						class="right-toggle"
						class:is-right={answer.right}
						title={$t('design.right_answer')}
					>
						<input
							type="checkbox"
							class="sr-only"
							bind:checked={answer.right}
							aria-label="{$t('design.right_answer')} {index + 1}"
						/>
						<svg class="h-6 w-6" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 13l4 4L19 7" /></svg>
					</label>
					<button
						type="button"
						class="icon-btn my-auto w-9 sm:mr-1 sm:w-11"
						aria-label={$t('design.remove_answer')}
						title={$t('design.remove_answer')}
						onclick={() => {
							data.questions[selected_question].answers.splice(index, 1);
							data.questions[selected_question].answers =
								data.questions[selected_question].answers;
						}}><svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 18L18 6M6 6l12 12" /></svg></button
					>
				</div>
			</div>
		{/each}
	{/if}
	{#if data.questions[selected_question].answers.length < 4}
		<button
			class="border-field text-primary hover:bg-surface-2 min-h-15 rounded-2xl border-2 border-dashed font-bold transition"
			type="button"
			onclick={add_answer}
		>
			+ {$t('editor_page.add_an_answer')}
		</button>
	{/if}
</div>

<style>
	.answer-right {
		border-color: var(--success);
	}
	.right-toggle {
		display: grid;
		width: 2.75rem;
		height: 2.75rem;
		margin-block: auto;
		flex-shrink: 0;
		cursor: pointer;
		place-items: center;
		border: 2px solid var(--field);
		border-radius: 0.75rem;
		color: transparent;
	}
	.right-toggle:hover {
		color: var(--field);
	}
	.right-toggle.is-right {
		border-color: #0f766e;
		background-color: #0f766e;
		color: #ffffff;
	}
	.right-toggle:focus-within {
		outline: 3px solid var(--focus);
		outline-offset: 2px;
	}
</style>
