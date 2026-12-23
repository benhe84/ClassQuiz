<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import { QuizQuestionType, type Question } from '$lib/quiz_types';

	const { t } = getLocalization();

	interface Props {
		scores: { [key: string]: string };
		questions: Question[];
		answers: { right: boolean }[][];
	}

	let { scores, questions, answers }: Props = $props();

	let values = $derived(Object.values(scores).map((score) => parseInt(score) || 0));
	let average = $derived(
		values.length ? Math.round(values.reduce((sum, v) => sum + v, 0) / values.length) : 0
	);
	let stats = $derived([
		{ label: $t('results_page.general_overview.players'), value: values.length },
		{ label: $t('results_page.general_overview.average_score'), value: average },
		{
			label: $t('results_page.general_overview.highest_score'),
			value: values.length ? Math.max(...values) : 0
		},
		{
			label: $t('results_page.general_overview.lowest_score'),
			value: values.length ? Math.min(...values) : 0
		}
	]);

	// Frage mit dem kleinsten Anteil richtiger Antworten
	let hardest = $derived.by(() => {
		let result: { question: Question; right: number; total: number } | null = null;
		questions.forEach((question, i) => {
			if (question.type === QuizQuestionType.VOTING || question.type === QuizQuestionType.SLIDE)
				return;
			const total = answers[i]?.length ?? 0;
			if (total === 0) return;
			const right = answers[i].filter((a) => a.right).length;
			if (result === null || right / total < result.right / result.total)
				result = { question, right, total };
		});
		return result as { question: Question; right: number; total: number } | null;
	});
</script>

<div class="flex flex-col gap-8">
	<dl class="grid grid-cols-2 gap-6 sm:grid-cols-4">
		{#each stats as stat}
			<div class="flex flex-col-reverse">
				<dt class="text-secondary">{stat.label}</dt>
				<dd class="font-display text-5xl leading-tight font-extrabold tabular-nums">{stat.value}</dd>
			</div>
		{/each}
	</dl>

	{#if hardest && hardest.right < hardest.total}
		<div class="stage dark rounded-2xl px-6 py-5 sm:px-7">
			<p class="text-secondary">{$t('design.hardest')}</p>
			<p class="font-display mt-1 text-2xl font-bold">{@html hardest.question.question}</p>
			<p class="text-secondary mt-2">
				{$t('design.hardest_text', { right: hardest.right, total: hardest.total })}
			</p>
		</div>
	{/if}
</div>
