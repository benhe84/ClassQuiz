<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import { QuizQuestionType, type Question } from '$lib/quiz_types';
	import AnswerShape from '$lib/components/AnswerShape.svelte';
	import { get_question_stats } from './stats';

	const { t } = getLocalization();

	interface Props {
		scores: Record<string, string>;
		custom_field: Record<string, string>;
		questions: Question[];
		answers: { username: string; right: boolean; answer: string }[][];
		hardest: number | null;
		teams?: Record<string, number>;
	}

	let { scores, custom_field, questions, answers, hardest, teams = {} }: Props = $props();

	const plain = (html: string) => (html ?? '').replace(/<[^>]*>/g, '');

	// Folien haben keine Antworten und stehen deshalb nicht in der Übersicht
	let columns = $derived(
		get_question_stats(questions, answers)
			.map((stat, index) => ({ ...stat, index, question: questions[index] }))
			.filter((c) => c.question.type !== QuizQuestionType.SLIDE)
	);
	let rated_count = $derived(columns.filter((c) => c.rated).length);
	let names = $derived([
		...new Set([...Object.keys(scores), ...answers.flat().map((a) => a.username)])
	]);
	let rows = $derived(
		names
			.map((name) => {
				const given = columns.map((c) => answers[c.index]?.find((a) => a.username === name));
				return {
					name,
					given,
					score: parseInt(scores[name]) || 0,
					right: given.filter((a, i) => columns[i].rated && a?.right).length
				};
			})
			.sort((a, b) => b.score - a.score)
	);
	let has_custom_field = $derived(Object.values(custom_field).some(Boolean));
</script>

<div class="table-wrap">
	<table class="table matrix">
		<thead>
			<tr>
				<th scope="col" class="name">{$t('result_page.player_name')}</th>
				{#if has_custom_field}<th scope="col">{$t('design.extra_field')}</th>{/if}
				{#each columns as column}
					<th
						scope="col"
						class="cell"
						class:hardest={column.index === hardest}
						title={plain(column.question.question)}
					>
						<span class="sr-only">{$t('words.question')}</span>
						{column.index + 1}
					</th>
				{/each}
				<th scope="col" class="text-right">{$t('words.correct')}</th>
				<th scope="col" class="text-right">{$t('result_page.player_score')}</th>
			</tr>
		</thead>
		<tbody>
			{#each rows as row}
				<tr>
					<th scope="row" class="name"
						>{#if teams[row.name] !== undefined}<span
								class="mr-2 inline-block align-[-0.15em]"
								style="color: var(--answer-{'abcd'[teams[row.name]]})"
								title={$t(`design.team_${teams[row.name]}`)}
								><AnswerShape index={teams[row.name]} class="h-4 w-4" /></span
							>{/if}{row.name}</th
					>
					{#if has_custom_field}<td class="whitespace-nowrap">{custom_field[row.name] ?? ''}</td>{/if}
					{#each row.given as answer, i}
						<td class="cell" class:hardest={columns[i].index === hardest}>
							{#if !answer}
								<span class="mark text-muted" title={$t('design.no_answer')}
									><span aria-hidden="true">–</span><span class="sr-only">{$t('design.no_answer')}</span></span
								>
							{:else if !columns[i].rated}
								<span class="mark bg-surface-2" title={answer.answer}
									><span aria-hidden="true">•</span><span class="sr-only">{answer.answer}</span></span
								>
							{:else if answer.right}
								<span class="mark right"
									><span aria-hidden="true">✓</span><span class="sr-only">{$t('words.correct')}</span></span
								>
							{:else}
								<span class="mark wrong" title={answer.answer}
									><span aria-hidden="true">✗</span><span class="sr-only">{$t('design.wrong_word')}</span></span
								>
							{/if}
						</td>
					{/each}
					<td class="text-right font-bold whitespace-nowrap tabular-nums">{row.right} / {rated_count}</td>
					<td class="text-right tabular-nums">{row.score}</td>
				</tr>
			{/each}
		</tbody>
		<tfoot>
			<tr>
				<th scope="row" class="name">{$t('design.class_right')}</th>
				{#if has_custom_field}<td></td>{/if}
				{#each columns as column}
					<td class="cell whitespace-nowrap tabular-nums" class:hardest={column.index === hardest}>
						{column.percent === null ? '–' : `${column.percent} %`}
					</td>
				{/each}
				<td></td>
				<td></td>
			</tr>
		</tfoot>
	</table>
</div>

<style>
	/* Die Namen bleiben beim seitlichen Scrollen stehen */
	.name {
		position: sticky;
		left: 0;
		z-index: 1;
		max-width: 13rem;
		background-color: var(--surface);
		/* Der Hintergrund verdeckt sonst die Zeilenlinie */
		box-shadow: inset 0 -1px var(--border);
		color: var(--text-primary);
		overflow-wrap: anywhere;
	}
	.cell {
		min-width: 3.5rem;
		padding: 0.3rem 0.25rem;
		text-align: center;
	}
	tbody th,
	tbody td {
		padding-block: 0.3rem;
	}
	tfoot .name,
	tbody tr:last-child .name {
		box-shadow: none;
	}
	tfoot th,
	tfoot td {
		padding-block: 0.75rem;
		font-weight: 700;
	}
	.hardest {
		background-color: color-mix(in srgb, #ffb020 18%, transparent);
		color: var(--text-primary);
	}
	.mark {
		display: inline-grid;
		width: 2.75rem;
		height: 1.75rem;
		place-items: center;
		border-radius: 0.5rem;
		font-weight: 700;
	}
	.right {
		background-color: color-mix(in srgb, var(--success) 18%, var(--surface));
		color: var(--success);
	}
	.wrong {
		background-color: color-mix(in srgb, var(--danger) 15%, var(--surface));
		color: var(--danger);
	}
</style>
