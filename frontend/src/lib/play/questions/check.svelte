<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import RichText from '$lib/components/RichText.svelte';
	import type { Question } from '$lib/quiz_types';
	import { answer_style } from '$lib/answer_style';
	import AnswerShape from '$lib/components/AnswerShape.svelte';

	interface Props {
		question: Question;
		selected_answer?: string;
		game_mode: any;
		disabled?: boolean;
	}

	let { question, selected_answer = $bindable(), game_mode, disabled = false }: Props = $props();
	let selected = $state([false, false, false, false]);

	const toggle = (i: number) => {
		selected[i] = !selected[i];
		const indexes = selected.flatMap((is_selected, index) => (is_selected ? [index] : []));
		selected_answer = indexes.length ? indexes.join('') : undefined;
	};
</script>

<div class="grid min-h-0 flex-1 auto-rows-fr grid-cols-2 gap-3">
	{#each question.answers as answer, i}
		<button
			type="button"
			class="answer"
			class:picked={selected[i]}
			aria-pressed={selected[i]}
			{disabled}
			style={answer_style(answer.color, i)}
			onclick={() => toggle(i)}
		>
			<AnswerShape index={i} class={game_mode === 'kahoot' ? 'h-24 w-24' : 'h-12 w-12 sm:h-16 sm:w-16'} />
			{#if game_mode !== 'kahoot'}<span><RichText text={answer.answer} plain /></span>{/if}
			{#if selected[i]}<span class="check" aria-hidden="true">✓</span>{/if}
		</button>
	{/each}
</div>

<style>
	.answer {
		position: relative;
		display: flex;
		min-width: 0;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		gap: 1rem;
		overflow: hidden;
		border-radius: 1.4rem;
		padding: 0.75rem;
		font-size: clamp(1.125rem, 3.5vw, 1.75rem);
		font-weight: 700;
		line-height: 1.2;
		overflow-wrap: anywhere;
	}
	.answer:last-child:nth-child(odd) {
		grid-column: span 2;
	}
	.picked {
		box-shadow: inset 0 0 0 7px var(--text-primary);
	}
	.check {
		position: absolute;
		top: 0.75rem;
		right: 0.75rem;
		display: grid;
		width: 2.25rem;
		height: 2.25rem;
		place-items: center;
		border-radius: 9999px;
		background-color: var(--text-primary);
		color: var(--bg);
	}
</style>
