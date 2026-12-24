<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { EditorData } from '$lib/quiz_types';
	import { getLocalization } from '$lib/i18n';

	interface Props {
		selected_question: number;
		data: EditorData;
	}

	let { selected_question, data = $bindable() }: Props = $props();
	const { t } = getLocalization();

	let question = $derived(data.questions[selected_question]);

	const add_pair = () => {
		question.answers = [...question.answers, { answer: '', match: '' }];
	};
	// Eine neue Frage startet mit drei leeren Paaren
	if (!Array.isArray(question.answers) || question.answers.length === 0) {
		data.questions[selected_question].answers = Array.from({ length: 3 }, () => ({
			answer: '',
			match: ''
		}));
	}
</script>

<p class="text-secondary mb-3">{$t('design.match_editor_hint')}</p>
<div class="flex flex-col gap-3">
	{#each question.answers as pair, i}
		<div class="border-field bg-surface flex overflow-hidden rounded-2xl border-2">
			<div class="grid min-w-0 flex-1 sm:grid-cols-[2fr_3fr]">
				<input
					bind:value={pair.answer}
					type="text"
					maxlength="150"
					class="min-h-14 min-w-0 bg-transparent px-4 text-lg font-semibold outline-offset-[-3px]"
					aria-label="{$t('design.term')} {i + 1}"
					placeholder={$t('design.term')}
				/>
				<input
					bind:value={pair.match}
					type="text"
					maxlength="250"
					class="border-base min-h-14 min-w-0 border-t bg-transparent px-4 text-lg outline-offset-[-3px] sm:border-t-0 sm:border-l"
					aria-label="{$t('design.explanation')} {i + 1}"
					placeholder={$t('design.explanation')}
				/>
			</div>
			<button
				type="button"
				class="icon-btn m-1.5 self-center"
				aria-label={$t('design.remove_pair')}
				title={$t('design.remove_pair')}
				onclick={() => (question.answers = question.answers.filter((_, n) => n !== i))}
				><svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 18L18 6M6 6l12 12" /></svg></button
			>
		</div>
	{/each}
	{#if question.answers.length < 10}
		<button
			class="border-field text-primary hover:bg-surface-2 min-h-15 rounded-2xl border-2 border-dashed font-bold transition"
			type="button"
			onclick={add_pair}>+ {$t('design.add_pair')}</button
		>
	{/if}
</div>
