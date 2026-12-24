<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import RichText from '$lib/components/RichText.svelte';
	import CodeBlock from '$lib/components/CodeBlock.svelte';
	import PartsSolution from '$lib/components/PartsSolution.svelte';
	import { QuizQuestionType } from '$lib/quiz_types';
	import { getLocalization } from '$lib/i18n';
	import type { Question } from '$lib/quiz_types';

	const { t } = getLocalization();

	interface Answer {
		username: string;
		answer: string;
		right: boolean;
		time_taken: number;
		score: number;
	}

	interface Props {
		question: Question;
		answers: Answer[];
	}

	let { question, answers }: Props = $props();

	const get_answer_count_for_answer = (answer: string): number => {
		let count = 0;
		let answer_id = 0;
		if (question.type === QuizQuestionType.CHECK) {
			for (let i = 0; i < question.answers.length; i++) {
				if (answer === question.answers[i].answer) {
					answer_id = i;
					break;
				}
			}
		}
		for (let i = 0; i < answers.length; i++) {
			const a = answers[i];
			if (question.type === QuizQuestionType.CHECK) {
				if (a.answer.includes(String(answer_id))) {
					count++;
				}
			} else if (a.answer === answer) {
				count++;
			}
		}
		return count;
	};
</script>

<div class="flex flex-col gap-6">
	<CodeBlock code={question.code} />
	<!-- Answer distribution -->
	{#if question.type === QuizQuestionType.MATCH || question.type === QuizQuestionType.GAP}
		<PartsSolution {question} />
	{:else if question.type !== QuizQuestionType.ORDER && question.type !== QuizQuestionType.RANGE}
		<div class="flex flex-col gap-3">
			{#each question.answers as answer}
				{@const count = get_answer_count_for_answer(answer.answer)}
				{@const percent = answers.length > 0 ? (count / answers.length) * 100 : 0}
				<div class="flex items-center gap-3">
					<span class="w-36 shrink-0 truncate font-semibold">
						<RichText text={answer.answer} plain />
					</span>
					<div class="h-2.5 flex-1 overflow-hidden rounded-full bg-surface-2">
						<div
							class="h-full rounded-full bg-[var(--success)]"
							style="width: {percent}%"
						></div>
					</div>
					<span class="w-8 flex-shrink-0 text-right font-bold tabular-nums">
						{count}
					</span>
					{#if question.type !== QuizQuestionType.VOTING && question.type !== QuizQuestionType.TEXT}
						<span class="w-5 flex-shrink-0 text-center">
							{#if answer.right}<span class="text-success font-bold">✓</span>{/if}
						</span>
					{/if}
				</div>
			{/each}
		</div>
	{/if}

	<!-- Per-player answers -->
	<div class="table-wrap">
		<table class="table">
			<thead>
				<tr>
					<th>
						{$t('result_page.player_name')}
					</th>
					{#if question.type !== QuizQuestionType.VOTING}
						<th>
							{$t('words.score')}
						</th>
					{/if}
					<th>
						{$t('result_page.time_taken')}
					</th>
					<th>
						{$t('words.answer')}
					</th>
					{#if question.type !== QuizQuestionType.VOTING}
						<th>
							{$t('words.correct')}?
						</th>
					{/if}
				</tr>
			</thead>
			<tbody>
				{#each answers as answer}
					<tr>
						<td>{answer.username}</td>
						{#if question.type !== QuizQuestionType.VOTING}
							<td>{answer.score}</td>
						{/if}
						<td>
							{(answer.time_taken / 1000).toFixed(3)}s
						</td>
						<td><RichText text={answer.answer} plain /></td>
						{#if question.type !== QuizQuestionType.VOTING}
							<td>
								{#if answer.right}✅{:else}❌{/if}
							</td>
						{/if}
					</tr>
				{/each}
			</tbody>
		</table>
	</div>
</div>