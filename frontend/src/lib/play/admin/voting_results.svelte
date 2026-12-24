<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import RichText from '$lib/components/RichText.svelte';
	import type { Question } from '$lib/quiz_types';
	import { QuizQuestionType } from '$lib/quiz_types';
	import { answer_style, get_answer_color } from '$lib/answer_style';
	import { getLocalization } from '$lib/i18n';
	import AnswerShape from '$lib/components/AnswerShape.svelte';

	const { t } = getLocalization();

	interface Props {
		data: any;
		question: Question;
	}

	let { data, question }: Props = $props();

	let bars = $derived(
		question.answers.map((answer, i) => ({
			text: answer.answer,
			color: get_answer_color(answer.color, i),
			right: question.type === QuizQuestionType.VOTING ? undefined : (answer.right ?? true),
			count: data.filter((d) => d.answer === answer.answer).length
		}))
	);
</script>

<ul class="flex w-full flex-col gap-1.5">
	{#each bars as bar, i}
		<li
			class="flex items-start gap-4 rounded-2xl px-4 py-[calc(var(--fit,1)*0.7rem)]"
			class:bg-surface={bar.right}
		>
			<span
				class="mt-1 grid h-10 w-10 shrink-0 place-items-center rounded-xl"
				style={answer_style(bar.color, i)}><AnswerShape index={i} class="h-6 w-6" /></span
			>
			<div class="flex min-w-0 flex-1 flex-col gap-2">
				<p
					class="text-[length:calc(var(--fit,1)*clamp(1.125rem,1.7vw,2rem))] leading-snug [overflow-wrap:anywhere] {bar.right
						? 'font-bold'
						: 'font-medium'}"
				>
					<RichText text={bar.text} plain />
				</p>
				<div class="bg-surface-2 h-3.5 overflow-hidden rounded-full">
					<div
						class="h-full rounded-full transition-[width] duration-700"
						style="width: {(bar.count / Math.max(1, data.length)) * 100}%; background-color: {bar.right ===
						false
							? 'var(--field)'
							: bar.color}"
					></div>
				</div>
			</div>
			<div class="w-26 shrink-0 text-right">
				<p
					class="font-display text-[length:calc(var(--fit,1)*2.25rem)] leading-none font-extrabold tabular-nums"
				>
					{bar.count}
				</p>
				{#if bar.right}<p class="text-warning mt-1.5 text-lg leading-none font-bold">
						✓ {$t('words.correct')}
					</p>{/if}
			</div>
		</li>
	{/each}
</ul>
