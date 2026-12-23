<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { QuizQuestionType } from '$lib/quiz_types';
	import type { QuizData } from '$lib/quiz_types';
	import MediaComponent from '$lib/editor/MediaComponent.svelte';
	import AnswerShape from '$lib/components/AnswerShape.svelte';
	import { answer_style } from '$lib/answer_style';
	import { getLocalization } from '$lib/i18n';

	interface Props {
		quiz_data: QuizData;
		selected_question: number;
		timer_res: string;
		answer_count: number;
		player_count: number;
	}

	let { quiz_data, selected_question, timer_res, answer_count, player_count }: Props = $props();

	const { t } = getLocalization();

	let question = $derived(quiz_data.questions[selected_question]);
	let time_up = $derived(timer_res === '0');
	let has_tiles = $derived(
		[QuizQuestionType.ABCD, QuizQuestionType.VOTING, QuizQuestionType.CHECK].includes(question.type)
	);
	let has_solution = $derived(
		[QuizQuestionType.ABCD, QuizQuestionType.CHECK].includes(question.type)
	);
</script>

<div class="flex flex-1 flex-col gap-6">
	<div class="flex flex-1 items-center gap-6 lg:gap-10">
		<div class="w-24 shrink-0 text-center lg:w-36">
			<p class="font-display text-6xl leading-none font-extrabold tabular-nums lg:text-8xl">{timer_res}</p>
			<p class="text-secondary mt-1 text-lg lg:text-xl">{$t('design.seconds')}</p>
		</div>
		<div class="flex min-w-0 flex-1 flex-col items-center gap-6">
			<h1 class="text-center text-4xl font-bold [overflow-wrap:anywhere] lg:text-6xl">
				{@html question.question}
			</h1>
			{#if question.image}
				<MediaComponent
					src={question.image}
					muted={false}
					css_classes="max-h-[34vh] rounded-2xl object-contain"
				/>
			{/if}
		</div>
		<div class="w-24 shrink-0 text-center lg:w-36">
			<p class="font-display text-6xl leading-none font-extrabold tabular-nums lg:text-8xl">
				{answer_count}
			</p>
			<p class="text-secondary mt-1 text-lg lg:text-xl">
				{$t('design.of_done', { total: player_count })}
			</p>
		</div>
	</div>

	{#if has_tiles}
		<div class="grid grid-cols-2 gap-4">
			{#each question.answers as answer, i}
				<div
					class="flex min-h-[15vh] items-center gap-5 rounded-3xl px-6 py-4 transition-opacity lg:px-8"
					style={answer_style(answer.color, i)}
					class:col-span-2={i === question.answers.length - 1 && i % 2 === 0}
					class:opacity-35={time_up && has_solution && !answer.right}
				>
					<AnswerShape index={i} class="h-10 w-10 lg:h-14 lg:w-14" />
					<span class="min-w-0 flex-1 text-2xl font-bold [overflow-wrap:anywhere] lg:text-4xl">
						{answer.answer}
					</span>
					{#if time_up && has_solution && answer.right}
						<span class="text-2xl font-bold lg:text-3xl">✓ {$t('words.correct')}</span>
					{/if}
				</div>
			{/each}
		</div>
	{:else if time_up}
		<div class="flex flex-wrap justify-center gap-4 pb-[6vh]">
			{#if question.type === QuizQuestionType.RANGE}
				<p class="solution">
					{question.answers.min_correct === question.answers.max_correct
						? question.answers.min_correct
						: `${question.answers.min_correct} – ${question.answers.max_correct}`}
				</p>
			{:else if Array.isArray(question.answers)}
				{#each question.answers as answer, i}
					<p class="solution">
						{#if question.type === QuizQuestionType.ORDER}{i + 1}.
						{/if}{answer.answer}
					</p>
				{/each}
			{/if}
		</div>
	{:else}
		<p class="text-secondary pb-[8vh] text-center text-2xl lg:text-3xl">
			{$t('admin_page.enter_answer_into_field')}
		</p>
	{/if}
</div>

<style>
	.solution {
		border-radius: 1.25rem;
		background-color: #0f766e;
		padding: 1.25rem 2rem;
		color: #ffffff;
		font-size: 2rem;
		font-weight: 700;
	}
</style>
