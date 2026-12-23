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
	import { fit } from '$lib/fit';
	import { getLocalization } from '$lib/i18n';

	interface Props {
		quiz_data: QuizData;
		selected_question: number;
		timer_res: string;
	}

	let { quiz_data, selected_question, timer_res }: Props = $props();

	const { t } = getLocalization();

	let question = $derived(quiz_data.questions[selected_question]);
	let time_up = $derived(timer_res === '0');
	let has_tiles = $derived(
		[QuizQuestionType.ABCD, QuizQuestionType.VOTING, QuizQuestionType.CHECK].includes(question.type)
	);
	// Lange Fragen starten kleiner und linksbündig, den Rest übernimmt "fit"
	let is_long = $derived(question.question.replace(/<[^>]*>/g, '').length > 75);
	let columns = $derived(
		!has_tiles || question.answers.length <= 6
			? 'grid-cols-2'
			: question.answers.length <= 9
				? 'grid-cols-3'
				: 'grid-cols-4'
	);
	let row_height = $derived(has_tiles && question.answers.length <= 4 ? 20 : 13);
	let has_solution = $derived(
		[QuizQuestionType.ABCD, QuizQuestionType.CHECK].includes(question.type)
	);
</script>

<div use:fit class="flex min-h-0 flex-1 flex-col gap-6 overflow-y-auto">
	<div
		class="flex flex-1 flex-col items-center justify-center gap-6"
		class:md:items-start={is_long && has_tiles}
	>
		<h1
			class="font-bold [overflow-wrap:anywhere] {is_long && has_tiles
				? 'md:text-left'
				: 'text-center'}"
			style="font-size: calc(var(--fit) * {is_long ? 'clamp(1.75rem, 3.4vw, 4rem)' : 'clamp(2.25rem, 4.8vw, 5.5rem)'})"
		>
			{@html question.question}
		</h1>
		{#if question.image}
			<MediaComponent
				src={question.image}
				muted={false}
				css_classes="max-h-[calc(var(--fit)*34vh)] rounded-2xl object-contain"
			/>
		{/if}
	</div>

	{#if has_tiles}
		<div class="grid auto-rows-fr gap-4 {columns}">
			{#each question.answers as answer, i}
				<div
					class="flex items-center gap-[calc(var(--fit)*1.5rem)] rounded-3xl px-6 py-[calc(var(--fit)*1.25rem)] transition-opacity lg:px-8"
					style="{answer_style(answer.color, i)} min-height: calc(var(--fit) * {row_height}vh)"
					class:col-span-2={columns === 'grid-cols-2' &&
						i === question.answers.length - 1 &&
						i % 2 === 0}
					class:opacity-35={time_up && has_solution && !answer.right}
				>
					<AnswerShape
						index={i}
						class="h-[calc(var(--fit)*clamp(2rem,3.8vw,4.5rem))] w-[calc(var(--fit)*clamp(2rem,3.8vw,4.5rem))]"
					/>
					<span
						class="min-w-0 flex-1 text-[length:calc(var(--fit)*clamp(1.375rem,2.5vw,3rem))] leading-tight font-bold [overflow-wrap:anywhere]"
					>
						{answer.answer}
						{#if time_up && has_solution && answer.right}
							<span class="block whitespace-nowrap">✓ {$t('words.correct')}</span>
						{/if}
					</span>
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
