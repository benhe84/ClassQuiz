<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { Abcd } from '$lib/quiztivity/types';
	import { getLocalization } from '$lib/i18n';
	import { answer_style } from '$lib/answer_style';
	import AnswerShape from '$lib/components/AnswerShape.svelte';

	interface Props {
		data: Abcd | undefined;
	}

	let { data = $bindable() }: Props = $props();

	if (!data) {
		data = {
			question: '',
			answers: []
		};
	}

	const { t } = getLocalization();
</script>

<div class="card flex flex-col gap-6 sm:p-7">
	<div>
		<label class="label" for="qt_question">{$t('words.question')}</label>
		<input id="qt_question" class="input text-xl font-bold" bind:value={data.question} />
	</div>
	<div class="grid gap-3 sm:grid-cols-2">
		{#each data.answers as answer, index}
			<div class="border-field flex flex-col overflow-hidden rounded-2xl border-2">
				<div class="flex">
					<span class="grid w-14 shrink-0 place-items-center" style={answer_style(null, index)}
						><AnswerShape {index} /></span
					>
					<input
						bind:value={answer.answer}
						class="min-h-14 min-w-0 flex-1 bg-transparent px-4 text-lg font-semibold outline-offset-[-3px]"
						aria-label="{$t('words.answer')} {index + 1}"
						placeholder={$t('editor.enter_answer')}
					/>
				</div>
				<label class="border-base flex min-h-12 cursor-pointer items-center gap-3 border-t px-4 font-semibold">
					<input type="checkbox" class="h-5 w-5" bind:checked={answer.correct} />
					{$t('design.right_answer')}
				</label>
			</div>
		{/each}
		{#if data.answers.length < 4}
			<button
				type="button"
				class="border-field text-primary hover:bg-surface-2 min-h-15 rounded-2xl border-2 border-dashed font-bold transition"
				onclick={() => {
					data.answers = [...data.answers, { ...{ answer: '', correct: false } }];
				}}>+ {$t('editor_page.add_an_answer')}</button
			>
		{/if}
	</div>
</div>
