<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { QuizQuestionType, type Question } from '$lib/quiz_types';
	import { get_gap_parts, get_gap_solutions } from '$lib/parts';
	import GapText from './GapText.svelte';
	import RichText from './RichText.svelte';

	interface Props {
		question: Question;
		class?: string;
	}

	/** Lösung für Fragen aus mehreren Teilen: Zuordnen und Lückentext */
	let { question, class: css = '' }: Props = $props();

	let solutions = $derived(
		question.type === QuizQuestionType.GAP ? get_gap_solutions(question.answers.text) : []
	);
</script>

{#if question.type === QuizQuestionType.MATCH}
	<dl class="pairs {css}">
		{#each question.answers as pair}
			<div class="pair">
				<dt><RichText text={pair.answer} plain /></dt>
				<dd><RichText text={pair.match} plain /></dd>
			</div>
		{/each}
	</dl>
{:else if question.type === QuizQuestionType.GAP}
	<GapText
		parts={get_gap_parts(question.answers.text)}
		is_code={question.answers.is_code}
		class={css}
	>
		{#snippet gap(i)}<mark class="filled">{solutions[i].join(' / ')}</mark>{/snippet}
	</GapText>
{/if}

<style>
	.pairs {
		display: grid;
		gap: 0.5em;
	}
	.pair {
		display: grid;
		grid-template-columns: minmax(0, 2fr) minmax(0, 3fr);
		gap: 0.25em 1em;
		border-radius: 0.75rem;
		background-color: var(--surface-2);
		padding: 0.6em 0.9em;
		overflow-wrap: anywhere;
	}
	dt {
		font-weight: 700;
	}
	.filled {
		border-radius: 0.3em;
		background-color: #0f766e;
		padding: 0.05em 0.4em;
		color: #fff;
		font-weight: 700;
	}
</style>
