<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { Abcd } from '$lib/quiztivity/types';
	import { answer_style } from '$lib/answer_style';
	import AnswerShape from '$lib/components/AnswerShape.svelte';

	interface Props {
		data: Abcd | undefined;
	}

	let { data }: Props = $props();

	let selected_answer: number | undefined = $state();

	const select_answer = (i: number) => {
		selected_answer = i;
	};
</script>

<div class="flex flex-col gap-8">
	<h1 class="text-center text-3xl font-bold sm:text-5xl">{data.question}</h1>
	<div class="grid gap-4 sm:grid-cols-2">
		{#each data.answers as answer, i}
			<button
				class="answer-tile min-h-28 text-xl transition-opacity sm:text-2xl"
				style={answer_style(null, i)}
				onclick={() => select_answer(i)}
				disabled={selected_answer !== undefined}
				class:opacity-35={selected_answer !== undefined && !answer.correct}
				class:picked={selected_answer === i}
			>
				<AnswerShape index={i} class="h-9 w-9" />
				<span class="min-w-0 flex-1 text-left">{answer.answer}</span>
				{#if selected_answer !== undefined && answer.correct}<span>✓</span>{/if}
			</button>
		{/each}
	</div>
</div>

<style>
	.picked {
		outline: 5px solid var(--text-primary);
		outline-offset: 2px;
	}
</style>
