<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import RichText from '$lib/components/RichText.svelte';
	import type { Question } from '$lib/quiz_types';
	import { fly } from 'svelte/transition';
	import QuestionTab from './question_tab_dropdown.svelte';
	import { QuizQuestionType } from '$lib/quiz_types';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();

	interface Props {
		questions: Question[];
		answers: {
			username: string;
			answer: string;
			right: boolean;
			tike_taken: number;
			score: number;
		}[][];
	}

	let { questions, answers }: Props = $props();

	const get_number_of_correct_answers = (q_index: number): number => {
		const q_answers = answers[q_index];
		let correct_answer = 0;
		for (const answer of q_answers) {
			if (answer.right) {
				correct_answer++;
			}
		}
		return correct_answer;
	};

	const toggle_dropdown = (q_index: number) => {
		question_open = question_open === q_index ? false : q_index;
	};

	let question_open: number | boolean = $state(false);
</script>

<ol class="card divide-line divide-y overflow-hidden p-0">
	{#each questions as question, i}
		<li>
			<button
				type="button"
				aria-expanded={question_open === i}
				class="hover:bg-surface-2 flex w-full flex-wrap items-center gap-x-4 gap-y-2 px-5 py-4 text-left transition"
				onclick={() => toggle_dropdown(i)}
			>
				<span class="text-muted w-6 font-bold">{i + 1}</span>
				<span class="min-w-0 flex-1 text-lg font-semibold"><RichText text={question.question} /></span>
				{#if question.type !== QuizQuestionType.VOTING && answers[i]?.length}
					{@const correct = get_number_of_correct_answers(i)}
					{@const percent = Math.round((correct / answers[i].length) * 100)}
					<span class="order-last flex w-full items-center gap-3 pl-10 sm:order-none sm:w-56 sm:pl-0">
						<span class="bg-surface-2 h-2.5 flex-1 overflow-hidden rounded-full">
							<span class="block h-full rounded-full bg-[var(--success)]" style="width: {percent}%"></span>
						</span>
						<span class="w-24 text-right font-bold tabular-nums">
							{correct} / {answers[i].length} ✓
						</span>
					</span>
				{/if}
				<svg class="text-muted h-5 w-5 shrink-0 transition-transform" class:rotate-180={question_open === i} fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true">
					<path d="M19 9l-7 7-7-7" />
				</svg>
			</button>
			{#if question_open === i}
				<div class="px-5 pt-1 pb-6 sm:pl-15" in:fly={{ y: -10, duration: 150 }}>
					<QuestionTab {question} answers={answers[i] ?? []} />
				</div>
			{/if}
		</li>
	{/each}
</ol>
