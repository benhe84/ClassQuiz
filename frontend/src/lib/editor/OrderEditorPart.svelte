<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { run } from 'svelte/legacy';

	import { getLocalization } from '$lib/i18n';
	import type { EditorData, OrderQuizAnswer } from '$lib/quiz_types';
	import { fade } from 'svelte/transition';
	import { flip } from 'svelte/animate';
	import { answer_colors, answer_style } from '$lib/answer_style';

	const { t } = getLocalization();

	interface Props {
		selected_question: number;
		data: EditorData;
	}

	let { selected_question, data = $bindable() }: Props = $props();

	const swapArrayElements = (arr: OrderQuizAnswer[], a: number, b: number): Array<any> => {
		let _arr = [...arr];
		let temp = _arr[a];
		_arr[a] = _arr[b];
		_arr[b] = temp;
		return _arr;
	};

	const move_item = (up: boolean, index: number) => {
		if (up) {
			data.questions[selected_question].answers = swapArrayElements(
				data.questions[selected_question].answers,
				index,
				index - 1
			);
		} else {
			data.questions[selected_question].answers = swapArrayElements(
				data.questions[selected_question].answers,
				index,
				index + 1
			);
		}
	};

	if (!Array.isArray(data.questions[selected_question].answers)) {
		data.questions[selected_question].answers = [];
	}
	for (let i = 0; i < data.questions[selected_question].answers.length; i++) {
		data.questions[selected_question].answers[i] = {
			answer: data.questions[selected_question].answers[i].answer,
			color: data.questions[selected_question].answers[i].color ?? undefined,
			id: i
		};
	}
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
		const answers = data.questions[selected_question].answers;
		data.questions[selected_question].answers = [
			...answers,
			{ answer: '', color: undefined, id: Date.now() }
		];
	};
</script>

<div class="flex flex-col gap-3">
	{#each data.questions[selected_question].answers as answer, index (answer.id)}
		<div
			animate:flip={{ duration: 200 }}
			out:fade={{ duration: 150 }}
			class="border-field bg-surface flex overflow-hidden rounded-2xl border-2"
		>
			<label
				class="relative grid w-14 shrink-0 cursor-pointer place-items-center text-xl font-extrabold"
				style={answer_style(answer.color, index)}
				title={$t('design.change_color')}
			>
				{index + 1}
				<input
					type="color"
					class="absolute inset-0 h-full w-full cursor-pointer opacity-0"
					aria-label={$t('design.change_color')}
					bind:value={answer.color}
				/>
			</label>
			<input
				bind:value={answer.answer}
				type="text"
				class="min-h-14 min-w-0 flex-1 bg-transparent px-4 text-lg font-semibold outline-offset-[-3px]"
				aria-label="{$t('words.answer')} {index + 1}"
				placeholder={$t('editor.enter_answer')}
			/>
			<div class="flex items-center p-1.5">
				<button type="button" class="icon-btn" aria-label={$t('design.move_up')} disabled={index === 0} onclick={() => move_item(true, index)}><svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15l7-7 7 7" /></svg></button>
				<button type="button" class="icon-btn" aria-label={$t('design.move_down')} disabled={index === data.questions[selected_question].answers.length - 1} onclick={() => move_item(false, index)}><svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M19 9l-7 7-7-7" /></svg></button>
				<button
					type="button"
					class="icon-btn"
					aria-label={$t('design.remove_answer')}
					onclick={() => {
						data.questions[selected_question].answers.splice(index, 1);
						data.questions[selected_question].answers =
							data.questions[selected_question].answers;
					}}><svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 18L18 6M6 6l12 12" /></svg></button>
			</div>
		</div>
	{/each}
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
