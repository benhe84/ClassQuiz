<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import RichText from '$lib/components/RichText.svelte';
	import CodeBlock from '$lib/components/CodeBlock.svelte';
	import PartsSolution from '$lib/components/PartsSolution.svelte';
	import MatchInput from '$lib/play/questions/match.svelte';
	import GapInput from '$lib/play/questions/gap.svelte';
	import type { Question } from '$lib/quiz_types';
	import { QuizQuestionType } from '$lib/quiz_types';
	import {
		get_gap_parts,
		get_gap_words,
		rate_gaps,
		rate_pairs,
		shuffle
	} from '$lib/parts';
	import { onDestroy } from 'svelte';
	import { flip } from 'svelte/animate';
	import { getLocalization } from '$lib/i18n';
	import { answer_style } from '$lib/answer_style';
	import Spinner from '$lib/Spinner.svelte';
	import AnswerShape from '$lib/components/AnswerShape.svelte';
	import MediaComponent from '$lib/editor/MediaComponent.svelte';

	interface Props {
		question: Question;
		number: number;
	}

	let { question, number }: Props = $props();

	const { t } = getLocalization();

	const total_time = Number(question.time);
	let time_left = $state(total_time);
	let done = $state(question.type === QuizQuestionType.SLIDE);
	let is_right: boolean | undefined = $state(undefined);

	const interval = setInterval(() => {
		if (done) return clearInterval(interval);
		time_left -= 1;
		if (time_left <= 0) {
			if (is_parts) check_parts();
			else finish(false);
		}
	}, 1000);
	onDestroy(() => clearInterval(interval));

	const finish = (right: boolean | undefined) => {
		if (done) return;
		done = true;
		is_right = question.type === QuizQuestionType.VOTING ? undefined : right;
	};

	const is_choice = [
		QuizQuestionType.ABCD,
		QuizQuestionType.VOTING,
		QuizQuestionType.CHECK
	].includes(question.type ?? QuizQuestionType.ABCD);

	// Auswahl
	let selected = $state<boolean[]>(is_choice ? question.answers.map(() => false) : []);
	const choose = (i: number) => {
		if (done) return;
		selected[i] = !selected[i];
		if (question.type !== QuizQuestionType.CHECK) finish(question.answers[i].right);
	};
	const check_selection = () => finish(question.answers.every((a, i) => a.right === selected[i]));

	// Text
	let text_input = $state('');
	const check_text = (e: Event) => {
		e.preventDefault();
		const given = text_input.trim();
		finish(
			question.answers.some((a) =>
				a.case_sensitive
					? a.answer.trim() === given
					: a.answer.trim().toLowerCase() === given.toLowerCase()
			)
		);
	};

	// Zahlenbereich
	let slider_value = $state<number[]>([
		question.type === QuizQuestionType.RANGE
			? Math.round((question.answers.max + question.answers.min) / 2)
			: 0
	]);
	const check_range = () =>
		finish(
			slider_value[0] >= question.answers.min_correct &&
				slider_value[0] <= question.answers.max_correct
		);

	// Zuordnen und Lückentext
	let given: string[] = $state([]);
	let part_result: boolean[] = $state([]);
	const is_parts = [QuizQuestionType.MATCH, QuizQuestionType.GAP].includes(question.type);
	const options =
		question.type === QuizQuestionType.MATCH ? shuffle(question.answers.map((a) => a.match)) : [];
	const gap_words =
		question.type === QuizQuestionType.GAP ? get_gap_words(question.answers) : null;
	const words = gap_words && shuffle(gap_words);
	const check_parts = () => {
		part_result =
			question.type === QuizQuestionType.MATCH
				? rate_pairs(question.answers, given)
				: rate_gaps(question.answers, given);
		finish(part_result.every(Boolean));
	};

	// Reihenfolge
	const original =
		question.type === QuizQuestionType.ORDER
			? question.answers.map((a, id) => ({ answer: a.answer, color: a.color, id }))
			: [];
	let order = $state([...original].sort(() => Math.random() - 0.5));
	const move = (i: number, by: -1 | 1) => {
		const copy = [...order];
		[copy[i], copy[i + by]] = [copy[i + by], copy[i]];
		order = copy;
	};
	const check_order = () => {
		finish(order.every((a, i) => a.id === i));
		order = [...original];
	};
	$effect(() => {
		if (done && question.type === QuizQuestionType.ORDER) order = [...original];
	});
</script>

<div class="flex flex-1 flex-col gap-7">
	{#if question.type !== QuizQuestionType.SLIDE}
		<div class="flex flex-col gap-2.5">
			<div class="flex justify-between text-lg font-bold">
				<span>{$t('words.question')} {number}</span>
				<span class="tabular-nums">{Math.max(time_left, 0)} s</span>
			</div>
			<div class="bg-surface-2 h-3 overflow-hidden rounded-full">
				<div
					class="h-full rounded-full bg-[var(--link)] transition-all duration-1000 ease-linear"
					style="width: {Math.max(0, (time_left / total_time) * 100)}%"
				></div>
			</div>
		</div>
		<h1 class="text-3xl font-bold sm:text-4xl"><RichText text={question.question} /></h1>
		<CodeBlock code={question.code} />
	{/if}

	{#if question.image}
		<div class="flex">
			<MediaComponent src={question.image} css_classes="max-h-[40vh] rounded-2xl object-contain" />
		</div>
	{/if}

	{#if is_choice}
		<div class="grid gap-3 sm:grid-cols-2">
			{#each question.answers as answer, i}
				<button
					type="button"
					class="answer-tile min-h-24 text-left text-xl transition-opacity"
					style={answer_style(answer.color, i)}
					class:picked={selected[i]}
					class:opacity-40={done && question.type !== QuizQuestionType.VOTING && !answer.right}
					aria-pressed={selected[i]}
					disabled={done}
					onclick={() => choose(i)}
				>
					<AnswerShape index={i} class="h-8 w-8" />
					<span class="min-w-0 flex-1"><RichText text={answer.answer} plain /></span>
					{#if done && answer.right}<span>✓ {$t('words.correct')}</span>{/if}
				</button>
			{/each}
		</div>
		{#if question.type === QuizQuestionType.CHECK && !done}
			<button
				type="button"
				class="btn btn-ink btn-lg self-start"
				disabled={!selected.some(Boolean)}
				onclick={check_selection}>{$t('words.submit')}</button
			>
		{/if}
	{:else if question.type === QuizQuestionType.RANGE}
		{#await import('svelte-range-slider-pips')}
			<Spinner my_20={false} />
		{:then c}
			<div class="flex flex-col gap-6" class:pointer-events-none={done}>
				<p class="font-display text-center text-6xl font-extrabold tabular-nums">{slider_value[0]}</p>
				<c.default
					bind:values={slider_value}
					min={question.answers.min}
					max={question.answers.max}
					pips
					all="label"
				/>
			</div>
		{/await}
		{#if !done}
			<button type="button" class="btn btn-ink btn-lg self-start" onclick={check_range}>
				{$t('words.submit')}
			</button>
		{/if}
	{:else if question.type === QuizQuestionType.TEXT}
		<form class="flex flex-wrap items-end gap-3" onsubmit={check_text}>
			<div class="min-w-0 flex-1 basis-64">
				<label class="label" for="practice_text">{$t('words.answer')}</label>
				<input id="practice_text" class="input text-xl" autocomplete="off" disabled={done} bind:value={text_input} />
			</div>
			<button type="submit" class="btn btn-ink min-h-12" disabled={!text_input || done}>
				{$t('words.submit')}
			</button>
		</form>
	{:else if question.type === QuizQuestionType.ORDER}
		<ol class="flex flex-col gap-3">
			{#each order as answer, i (answer.id)}
				<li class="card flex items-center gap-2 p-2 pl-5" animate:flip={{ duration: 200 }}>
					<span class="text-muted w-6 font-bold">{i + 1}</span>
					<span class="min-w-0 flex-1 text-xl font-bold"><RichText text={answer.answer} plain /></span>
					{#if !done}
						<button type="button" class="icon-btn" aria-label={$t('design.move_up')} disabled={i === 0} onclick={() => move(i, -1)}><svg class="h-7 w-7" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15l7-7 7 7" /></svg></button>
						<button type="button" class="icon-btn" aria-label={$t('design.move_down')} disabled={i === order.length - 1} onclick={() => move(i, 1)}><svg class="h-7 w-7" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M19 9l-7 7-7-7" /></svg></button>
					{/if}
				</li>
			{/each}
		</ol>
		{#if !done}
			<button type="button" class="btn btn-ink btn-lg self-start" onclick={check_order}>
				{$t('words.submit')}
			</button>
		{/if}
	{:else if question.type === QuizQuestionType.MATCH}
		<MatchInput
			terms={question.answers.map((a) => a.answer)}
			{options}
			bind:given
			disabled={done}
		/>
	{:else if question.type === QuizQuestionType.GAP}
		<GapInput
			parts={get_gap_parts(question.answers.text)}
			{words}
			is_code={question.answers.is_code}
			bind:given
			disabled={done}
		/>
	{:else if question.type === QuizQuestionType.SLIDE}
		{#await import('$lib/play/admin/slide.svelte')}
			<Spinner my_20={false} />
		{:then c}
			<c.default {question} />
		{/await}
	{/if}

	{#if is_parts && !done}
		<button
			type="button"
			class="btn btn-ink btn-lg self-start"
			disabled={!given.some((g) => g.trim())}
			onclick={check_parts}>{$t('words.submit')}</button
		>
	{/if}

	{#if done && question.type !== QuizQuestionType.SLIDE}
		<div
			class="rounded-2xl px-6 py-5 {is_right ? 'bg-[#0f766e] text-white' : 'bg-[#14183a] text-white'}"
			role="status"
		>
			<p class="font-display text-2xl font-bold">
				{is_right === undefined
					? $t('design.voted')
					: is_right
						? $t('design.correct')
						: part_result.some(Boolean)
							? $t('design.partly')
							: $t('design.wrong')}
			</p>
			{#if question.type === QuizQuestionType.TEXT}
				<p class="mt-1 text-lg">
					{$t('design.solution')}: <RichText
						text={question.answers.map((a) => a.answer).join(', ')}
						plain
					/>
				</p>
			{:else if question.type === QuizQuestionType.RANGE}
				<p class="mt-1 text-lg">
					{$t('design.solution')}: {question.answers.min_correct === question.answers.max_correct
						? question.answers.min_correct
						: `${question.answers.min_correct} – ${question.answers.max_correct}`}
				</p>
			{:else if is_parts}
				<p class="mt-1 text-lg">
					{$t('design.parts_right', {
						n: part_result.filter(Boolean).length,
						total: part_result.length
					})}
				</p>
			{/if}
		</div>
		{#if is_parts && !is_right}
			<section class="flex flex-col gap-3">
				<h2 class="section-title">{$t('design.solution')}</h2>
				<PartsSolution {question} class="text-lg" />
			</section>
		{/if}
	{/if}
</div>

<style>
	.picked {
		outline: 5px solid var(--text-primary);
		outline-offset: -5px;
	}
</style>
