<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { PageData } from './$types';
	import { browser } from '$app/environment';
	import { getLocalization } from '$lib/i18n';
	import { QuizQuestionType, type Question } from '$lib/quiz_types';
	import SourceList from '$lib/components/SourceList.svelte';

	let { data }: { data: PageData } = $props();
	const { t } = getLocalization();
	const quiz = data.quiz;

	let with_images = $state(true);
	let with_solution = $state(true);

	// Folien enthalten keine Frage. Die Reihenfolge wird einmal gemischt, sonst stünde die Lösung schon da.
	const shuffle = (n: number): number[] => {
		const order = [...Array(n).keys()];
		if (n < 2) return order;
		do {
			for (let i = n - 1; i > 0; i--) {
				const j = Math.floor(Math.random() * (i + 1));
				[order[i], order[j]] = [order[j], order[i]];
			}
		} while (order.every((v, i) => v === i));
		return order;
	};
	const questions = (quiz?.questions ?? [])
		.filter((q: Question) => q.type !== QuizQuestionType.SLIDE)
		.map((q: Question) => ({
			...q,
			type: q.type ?? QuizQuestionType.ABCD,
			order: q.type === QuizQuestionType.ORDER && browser ? shuffle(q.answers.length) : []
		}));

	const letter = (i: number) => String.fromCharCode(65 + i);
	const right_letters = (q) =>
		q.answers.flatMap((a, i) => (a.right ? [`${letter(i)}) ${a.answer}`] : [])).join(', ');
	const solution = (q): string => {
		if (q.type === QuizQuestionType.RANGE)
			return q.answers.min_correct === q.answers.max_correct
				? String(q.answers.min_correct)
				: `${q.answers.min_correct} – ${q.answers.max_correct}`;
		if (q.type === QuizQuestionType.TEXT)
			return q.answers.map((a) => a.answer).join(` ${$t('design.or')} `);
		if (q.type === QuizQuestionType.ORDER) return q.answers.map((a) => a.answer).join(' → ');
		if (q.type === QuizQuestionType.VOTING) return $t('design.voted');
		return right_letters(q);
	};
</script>

<svelte:head>
	<title>{(quiz?.title ?? 'ClassQuiz').replace(/<[^>]*>/g, '')} - {$t('design.worksheet')}</title>
</svelte:head>

{#if !quiz}
	<div class="page page-narrow empty my-auto">
		<h1 class="page-title">{$t('design.quiz_gone')}</h1>
		<a href="/dashboard" class="btn btn-primary">{$t('words.dashboard')}</a>
	</div>
{:else}
	<div class="controls page page-narrow flex flex-wrap items-center gap-x-6 gap-y-3 pb-0!">
		<h1 class="page-title w-full">{$t('design.worksheet')}</h1>
		<label class="flex min-h-11 cursor-pointer items-center gap-2.5">
			<input type="checkbox" class="h-5 w-5" bind:checked={with_images} />
			{$t('design.with_images')}
		</label>
		<label class="flex min-h-11 cursor-pointer items-center gap-2.5">
			<input type="checkbox" class="h-5 w-5" bind:checked={with_solution} />
			{$t('design.with_solution')}
		</label>
		<button type="button" class="btn btn-primary sm:ml-auto" onclick={() => window.print()}
			>{$t('design.print')}</button
		>
	</div>

	<div class="paper">
		<section>
			<div class="fields">
				<span>{$t('words.name')}: <i></i></span><span>{$t('design.date')}: <i class="short"></i></span>
			</div>
			<h2>{@html quiz.title}</h2>
			{#if quiz.description}<p>{@html quiz.description}</p>{/if}
			<ol class="questions">
				{#each questions as q, n}
					<li>
						<p class="question"><b>{n + 1}.</b> <span>{@html q.question}</span></p>
						{#if with_images && q.image}
							<img
								src="/api/v1/storage/download/{q.image}"
								alt=""
								onerror={(e) => ((e.currentTarget as HTMLImageElement).style.display = 'none')}
							/>
						{/if}
						{#if q.type === QuizQuestionType.RANGE}
							<p class="hint">{$t('design.ws_range', { min: q.answers.min, max: q.answers.max })}</p>
							<p class="line half"></p>
						{:else if q.type === QuizQuestionType.TEXT}
							<p class="line"></p>
						{:else if q.type === QuizQuestionType.ORDER}
							<p class="hint">{$t('design.ws_order')}</p>
							<ul class="answers">
								{#each q.order as i}<li><span class="box"></span>{q.answers[i].answer}</li>{/each}
							</ul>
						{:else}
							{#if q.type === QuizQuestionType.CHECK}<p class="hint">{$t('design.ws_check')}</p>{/if}
							<ul class="answers">
								{#each q.answers as a, i}
									<li><span class="box"></span>{letter(i)}) {a.answer}</li>
								{/each}
							</ul>
						{/if}
					</li>
				{/each}
			</ol>
			{#if with_images}<SourceList quiz_id={quiz.id} class="sources" />{/if}
		</section>

		{#if with_solution}
			<section class="solution">
				<h2>{$t('design.solution')}: {@html quiz.title}</h2>
				<ol class="solutions">
					{#each questions as q, n}
						<li><b>{n + 1}.</b> <span>{@html q.question}<br /><strong>{solution(q)}</strong></span></li>
					{/each}
				</ol>
			</section>
		{/if}
	</div>
{/if}

<style>
	/* Papier bleibt auch im dunklen Modus weiß */
	.paper {
		--link: #14183a;
		--text-primary: #14183a;
		width: 100%;
		max-width: 48rem;
		margin: 1.5rem auto 4rem;
		color: #14183a;
		font-size: 1rem;
	}
	.paper section {
		border: 1px solid var(--border);
		border-radius: 1.125rem;
		background: #fff;
		padding: 2.5rem;
	}
	.solution {
		margin-top: 1.5rem;
	}
	h2 {
		font-size: 1.6rem;
		font-weight: 800;
		overflow-wrap: anywhere;
	}
	.fields {
		display: flex;
		gap: 1.5rem;
		margin-bottom: 1.75rem;
	}
	.fields span {
		display: flex;
		flex: 2;
		gap: 0.5rem;
		align-items: flex-end;
	}
	.fields span:last-child {
		flex: 1;
	}
	.fields i {
		flex: 1;
		border-bottom: 1px solid #14183a;
	}
	.questions > li {
		margin-top: 1.6rem;
		break-inside: avoid;
	}
	.question,
	.solutions li {
		display: flex;
		gap: 0.6rem;
		font-size: 1.0625rem;
	}
	.question span {
		font-weight: 600;
		overflow-wrap: anywhere;
	}
	.solutions li {
		margin-top: 0.9rem;
		break-inside: avoid;
	}
	img {
		max-height: 13rem;
		max-width: 100%;
		margin: 0.6rem 0 0 1.6rem;
	}
	.hint {
		margin: 0.3rem 0 0 1.6rem;
		color: #3c4166;
	}
	.answers {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 0.6rem 1.5rem;
		margin: 0.6rem 0 0 1.6rem;
	}
	.answers li {
		display: flex;
		gap: 0.6rem;
		overflow-wrap: anywhere;
	}
	.box {
		flex: none;
		width: 1.35rem;
		height: 1.35rem;
		border: 1.5px solid #14183a;
		border-radius: 0.25rem;
	}
	.line {
		height: 2.4rem;
		margin-left: 1.6rem;
		border-bottom: 1px solid #14183a;
	}
	.half {
		width: 40%;
	}
	.paper :global(.sources) {
		margin-top: 2rem;
		font-size: 0.8125rem;
	}
	.paper :global(.sources h2) {
		font-size: 0.9375rem;
	}
	@media (max-width: 640px) {
		.paper section {
			border-radius: 0;
			padding: 1.5rem 1rem;
		}
		.answers {
			grid-template-columns: 1fr;
		}
	}
	@media print {
		.controls {
			display: none !important;
		}
		.paper {
			max-width: none;
			margin: 0;
			font-size: 11.5pt;
		}
		.paper section {
			border: 0;
			border-radius: 0;
			padding: 0;
		}
		.solution {
			margin: 0;
			break-before: page;
		}
	}
</style>
