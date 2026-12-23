<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { EditorData, TextQuizAnswer } from '$lib/quiz_types';
	import { getLocalization } from '$lib/i18n';

	interface Props {
		selected_question: number;
		data: EditorData;
	}

	let { selected_question, data = $bindable() }: Props = $props();

	const { t } = getLocalization();

	if (!Array.isArray(data.questions[selected_question].answers)) {
		data.questions[selected_question].answers = [];
	}

	for (let i = 0; i < data.questions[selected_question].answers.length; i++) {
		data.questions[selected_question].answers[i] = {
			answer: data.questions[selected_question].answers[i].answer,
			case_sensitive: data.questions[selected_question].answers[i].case_sensitive ?? false
		};
	}

	const get_empty_answer = (): TextQuizAnswer => {
		return {
			answer: '',
			case_sensitive: false
		};
	};

	const add_answer = () => {
		data.questions[selected_question].answers = [
			...data.questions[selected_question].answers,
			get_empty_answer()
		];
	};
</script>

<p class="text-secondary mb-3">{$t('design.text_hint')}</p>
<div class="grid gap-3 sm:grid-cols-2">
	{#if Array.isArray(data.questions[selected_question].answers)}
		{#each data.questions[selected_question].answers as answer, index}
			<div class="border-field bg-surface flex flex-col overflow-hidden rounded-2xl border-2">
				<div class="flex">
					<input
						bind:value={answer.answer}
						type="text"
						class="min-h-14 min-w-0 flex-1 bg-transparent px-4 text-lg font-semibold outline-offset-[-3px]"
						aria-label="{$t('words.answer')} {index + 1}"
						placeholder={$t('editor.enter_answer')}
					/>
					<button
						type="button"
						class="icon-btn m-1.5"
						aria-label={$t('design.remove_answer')}
						title={$t('design.remove_answer')}
						onclick={() => {
							data.questions[selected_question].answers.splice(index, 1);
							data.questions[selected_question].answers =
								data.questions[selected_question].answers;
						}}><svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 18L18 6M6 6l12 12" /></svg></button
					>
				</div>
				<label class="border-base flex min-h-12 cursor-pointer items-center gap-3 border-t px-4">
					<input type="checkbox" class="h-5 w-5" bind:checked={answer.case_sensitive} />
					{$t('design.case')}
				</label>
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
