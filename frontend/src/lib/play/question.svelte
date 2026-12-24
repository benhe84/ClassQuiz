<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import RichText from '$lib/components/RichText.svelte';
	import CodeBlock from '$lib/components/CodeBlock.svelte';
	import MatchInput from './questions/match.svelte';
	import GapInput from './questions/gap.svelte';
	import type { Question } from '$lib/quiz_types';
	import { QuizQuestionType } from '$lib/quiz_types';
	import { socket } from '$lib/socket';
	import Spinner from '../Spinner.svelte';
	import { getLocalization } from '$lib/i18n';
	import { flip } from 'svelte/animate';
	import { answer_style } from '$lib/answer_style';
	import AnswerShape from '$lib/components/AnswerShape.svelte';
	import { onDestroy } from 'svelte';
	import MediaComponent from '$lib/editor/MediaComponent.svelte';

	const { t } = getLocalization();

	interface Props {
		question: Question;
		game_mode: any;
		question_index: string | number;
		solution: any;
	}

	let {
		question = $bindable(),
		game_mode = $bindable(),
		question_index,
		solution
	}: Props = $props();

	if (question.type === undefined) {
		question.type = QuizQuestionType.ABCD;
	} else {
		question.type = QuizQuestionType[question.type];
	}

	let timer_res = $state(question.time);
	let selected_answer: string = $state();
	let answered = $state(false);

	let timer_interval: ReturnType<typeof setInterval>;
	onDestroy(() => clearInterval(timer_interval));
	const timer = (time: string) => {
		let seconds = Number(time);
		timer_interval = setInterval(() => {
			if (timer_res === '0') {
				clearInterval(timer_interval);
				return;
			} else {
				seconds--;
			}
			timer_res = seconds.toString();
		}, 1000);
	};

	socket.on('everyone_answered', (_) => {
		timer_res = '0';
	});

	timer(question.time);

	$effect(() => {
		if (solution !== undefined) timer_res = '0';
	});

	const selectAnswer = (answer: string) => {
		selected_answer = answer;
		answered = true;
		socket.emit('submit_answer', { question_index, answer });
	};

	const select_complex_answer = (data) => {
		selected_answer = 'a';
		answered = true;
		const new_array = data.map((d) => ({ answer: d.answer }));
		socket.emit('submit_answer', {
			question_index,
			answer: 'a',
			complex_answer: new_array
		});
	};

	let text_input = $state('');
	let slider_value = $state([0]);

	if (question.type === QuizQuestionType.RANGE) {
		slider_value[0] =
			(question.answers.max - question.answers.min) / 2 + question.answers.min;
	}

	// Zuordnen und Lückentext
	let given: string[] = $state([]);
	const is_parts = [QuizQuestionType.MATCH, QuizQuestionType.GAP].includes(question.type);
	const part_count =
		question.type === QuizQuestionType.MATCH
			? question.answers.terms.length
			: question.type === QuizQuestionType.GAP
				? question.answers.parts.length - 1
				: 0;
	let given_count = $derived(given.filter((g) => g.trim()).length);
	const submit_parts = () => select_complex_answer(given.map((answer) => ({ answer })));

	const set_answer_if_not_set_range = (time) => {
		// Jeder richtige Teil zählt, deshalb geht bei Zeitablauf nichts Ausgefülltes verloren
		if (is_parts && !answered && time === '0' && given_count > 0) submit_parts();
		if (question.type !== QuizQuestionType.RANGE) return;
		if (selected_answer === undefined && time === '0') {
			selected_answer = `${slider_value[0]}`;
			selectAnswer(selected_answer);
		}
	};

	if (question.type === QuizQuestionType.ORDER) {
		for (let i = 0; i < question.answers.length; i++) {
			question.answers[i] = { ...question.answers[i], id: i };
		}
	}

	const swapArrayElements = (arr, a: number, b: number) => {
		let _arr = [...arr];
		let temp = _arr[a];
		_arr[a] = _arr[b];
		_arr[b] = temp;
		return _arr;
	};

	$effect(() => {
		set_answer_if_not_set_range(timer_res);
	});

	let timer_pct = $derived(
		(100 / parseInt(question.time)) * parseInt(timer_res)
	);
</script>


{#snippet submit_button(disabled: boolean, onclick: () => void)}
	<button type="button" {disabled} {onclick} class="btn btn-ink btn-lg min-h-15 w-full text-lg">
		{selected_answer !== undefined && answered ? $t('design.sent') : $t('words.submit')}
	</button>
{/snippet}

<div class="bg-base mx-auto flex h-dvh w-full max-w-5xl flex-col gap-4 overflow-hidden px-4 py-5">
	{#if timer_res !== '0'}
		<div class="flex flex-col gap-2.5">
			<div class="flex justify-between px-1 text-lg font-bold">
				<span>{$t('words.question')} {Number(question_index) + 1}</span>
				<span class="tabular-nums">{timer_res} s</span>
			</div>
			<div class="bg-surface-2 h-3 overflow-hidden rounded-full">
				<div
					class="h-full rounded-full bg-[var(--link)] transition-all duration-1000 ease-linear"
					style="width: {timer_pct}%"
				></div>
			</div>
		</div>

		{#if game_mode === 'normal'}
			<h1 class="px-1 text-2xl font-bold sm:text-3xl"><RichText text={question.question} /></h1>
			<CodeBlock code={question.code} class="shrink-0 max-h-[35vh]" />
			{#if question.image}
				<div class="flex max-h-[25vh] justify-center">
					<MediaComponent src={question.image} css_classes="max-h-[25vh] rounded-xl object-contain" />
				</div>
			{/if}
		{/if}

		{#if question.type === QuizQuestionType.ABCD || question.type === QuizQuestionType.VOTING}
			<div class="grid min-h-0 flex-1 auto-rows-fr grid-cols-2 gap-3">
				{#each question.answers as answer, i}
					<button
						class="answer"
						class:picked={selected_answer === answer.answer}
						style={answer_style(answer.color, i)}
						disabled={selected_answer !== undefined}
						aria-pressed={selected_answer === answer.answer}
						onclick={() => selectAnswer(answer.answer)}
					>
						<AnswerShape index={i} class={game_mode === 'kahoot' ? 'h-24 w-24' : 'h-12 w-12 sm:h-16 sm:w-16'} />
						{#if game_mode !== 'kahoot'}<span><RichText text={answer.answer} plain /></span>{/if}
					</button>
				{/each}
			</div>
			{#if selected_answer !== undefined}
				<p class="py-2 text-center text-lg font-bold" role="status">{$t('design.sent')}</p>
			{/if}
		{:else if question.type === QuizQuestionType.RANGE}
			{#await import('svelte-range-slider-pips')}
				<Spinner />
			{:then c}
				<div class="flex flex-1 flex-col justify-center gap-8">
					<p class="font-display text-center text-7xl font-extrabold tabular-nums">{slider_value[0]}</p>
					<div class:pointer-events-none={selected_answer !== undefined}>
						<c.default
							bind:values={slider_value}
							bind:min={question.answers.min}
							bind:max={question.answers.max}
							id="pips-slider"
							pips
							all="label"
						/>
					</div>
				</div>
				{@render submit_button(selected_answer !== undefined, () => selectAnswer(slider_value[0]))}
			{/await}
		{:else if question.type === QuizQuestionType.TEXT}
			<div class="flex flex-1 flex-col justify-center gap-3">
				<label for="text_answer" class="text-lg font-bold">{$t('words.answer')}</label>
				<!-- svelte-ignore a11y_autofocus -->
				<input
					id="text_answer"
					type="text"
					bind:value={text_input}
					disabled={selected_answer !== undefined}
					autocomplete="off"
					autofocus
					class="input min-h-16 text-2xl font-bold"
				/>
			</div>
			{@render submit_button(!text_input || selected_answer !== undefined, () =>
				selectAnswer(text_input)
			)}
		{:else if question.type === QuizQuestionType.ORDER}
			<ol class="flex min-h-0 flex-1 flex-col justify-center gap-3 overflow-y-auto">
				{#each question.answers as answer, i (answer.id)}
					<li
						class="flex items-center gap-2 rounded-2xl p-2 pl-5"
						animate:flip={{ duration: 150 }}
						style={answer_style(answer.color, answer.id)}
					>
						<span class="min-w-0 flex-1 text-xl font-bold"><RichText text={answer.answer} plain /></span>
						<button
							onclick={() => {
								question.answers = swapArrayElements(question.answers, i, i - 1);
							}}
							class="move"
							type="button"
							aria-label={$t('design.move_up')}
							disabled={i === 0 || Boolean(selected_answer)}><svg class="h-7 w-7" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15l7-7 7 7" /></svg></button
						>
						<button
							onclick={() => {
								question.answers = swapArrayElements(question.answers, i, i + 1);
							}}
							class="move"
							type="button"
							aria-label={$t('design.move_down')}
							disabled={i === question.answers.length - 1 || Boolean(selected_answer)}
							><svg class="h-7 w-7" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M19 9l-7 7-7-7" /></svg></button
						>
					</li>
				{/each}
			</ol>
			{@render submit_button(Boolean(selected_answer), () => select_complex_answer(question.answers))}
		{:else if is_parts}
			<div class="min-h-0 flex-1 overflow-y-auto p-1">
				{#if question.type === QuizQuestionType.MATCH}
					<MatchInput {...question.answers} bind:given disabled={answered} />
				{:else}
					<GapInput {...question.answers} bind:given disabled={answered} />
				{/if}
			</div>
			{@render submit_button(answered || given_count < part_count, submit_parts)}
		{:else if question.type === QuizQuestionType.CHECK}
			{#await import('./questions/check.svelte')}
				<Spinner />
			{:then c}
				<p class="text-secondary px-1">{$t('design.pick_all')}</p>
				<c.default {question} bind:selected_answer {game_mode} disabled={answered} />
				{@render submit_button(!selected_answer || answered, () => selectAnswer(selected_answer))}
			{/await}
		{/if}
	{:else}
		<div class="my-auto flex flex-col items-center gap-3 text-center" role="status">
			<h1 class="text-4xl font-extrabold">
				{answered ? $t('design.sent') : $t('design.time_up')}
			</h1>
			<p class="text-secondary text-xl">{$t('design.look_up')}</p>
		</div>
	{/if}
</div>

<style>
	.answer {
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
	.answer:active:not(:disabled) {
		transform: scale(0.98);
	}
	.answer:disabled:not(.picked) {
		opacity: 0.45;
	}
	.answer:last-child:nth-child(odd) {
		grid-column: span 2;
	}
	.picked {
		box-shadow: inset 0 0 0 7px var(--text-primary);
	}
	.move {
		display: grid;
		width: 3.25rem;
		height: 3.25rem;
		place-items: center;
		border-radius: 0.875rem;
		background-color: rgba(0, 0, 0, 0.16);
	}
	.move:disabled {
		opacity: 0.35;
	}
</style>
