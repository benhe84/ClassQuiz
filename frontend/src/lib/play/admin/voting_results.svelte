<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { Question } from '$lib/quiz_types';
	import { QuizQuestionType } from '$lib/quiz_types';
	import { answer_style } from '$lib/answer_style';
	import AnswerShape from '$lib/components/AnswerShape.svelte';

	interface Props {
		data: any;
		question: Question;
	}

	let { data, question }: Props = $props();

	let bars = $derived(
		question.answers.map((answer, i) => ({
			text: answer.answer,
			style: answer_style(answer.color, i),
			right: question.type === QuizQuestionType.VOTING ? undefined : (answer.right ?? true),
			count: data.filter((d) => d.answer === answer.answer).length
		}))
	);
	let highest = $derived(Math.max(1, ...bars.map((bar) => bar.count)));
</script>

<ul class="flex w-full flex-col gap-3">
	{#each bars as bar, i}
		<li class="flex items-center gap-4 text-xl font-bold lg:text-2xl">
			<div
				class="relative flex min-h-16 min-w-16 items-center rounded-2xl transition-all"
				style="{bar.style} width: {(bar.count / highest) * 55}%"
				class:opacity-45={bar.right === false}
			>
				<AnswerShape index={i} class="mx-4 h-8 w-8" />
			</div>
			<span class="w-10 shrink-0 tabular-nums">{bar.count}</span>
			<span class="min-w-0 flex-1 [overflow-wrap:anywhere]">
				{@html bar.text}{#if bar.right}&nbsp;✓{/if}
			</span>
		</li>
	{/each}
</ul>
