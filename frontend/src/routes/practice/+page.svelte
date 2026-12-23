<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { page } from '$app/state';
	import { browser } from '$app/environment';
	import { getLocalization } from '$lib/i18n';
	import type { QuizData } from '$lib/quiz_types';
	import Spinner from '$lib/Spinner.svelte';
	import TitleScreen from '$lib/practice/title_screen.svelte';
	import Question from '$lib/practice/question.svelte';

	const { t } = getLocalization();

	let quiz: QuizData = $state();

	let selected_question = $state(-1);

	const get_quiz = async () => {
		const res = await fetch(`/api/v1/quiz/get/public/${page.url.searchParams.get('quiz_id')}`);
		if (!res.ok) {
			throw res.status;
		}
		quiz = await res.json();
		return quiz;
	};
	const quiz_request = browser ? get_quiz() : new Promise<QuizData>(() => {});
</script>

<svelte:head>
	<title>ClassQuiz - {$t('words.practice')}</title>
</svelte:head>

{#await quiz_request}
	<Spinner />
{:then _}
	<div class="mx-auto flex w-full max-w-4xl flex-1 flex-col px-4 py-10 sm:px-8">
		{#if selected_question === -1}
			<TitleScreen data={quiz} start={() => (selected_question = 0)} />
		{:else}
			{#key selected_question}
				<Question question={quiz.questions[selected_question]} number={selected_question + 1} />
			{/key}
			<nav class="mt-10 flex items-center justify-between gap-4 pr-14 sm:pr-0">
				<button class="btn btn-secondary btn-lg" onclick={() => (selected_question -= 1)}>
					{$t('words.back')}
				</button>
				<span class="font-bold">{selected_question + 1} / {quiz.questions.length}</span>
				{#if selected_question < quiz.questions.length - 1}
					<button class="btn btn-primary btn-lg" onclick={() => (selected_question += 1)}>
						{$t('words.next')}
					</button>
				{:else}
					<a href="/view/{quiz.id}" class="btn btn-primary btn-lg">{$t('words.finish')}</a>
				{/if}
			</nav>
		{/if}
	</div>
{:catch e}
	<div class="page page-narrow empty my-auto">
		<h1 class="page-title">
			{e === 404 || e === 400 ? $t('design.quiz_gone') : $t('error_page.unknown_error_text')}
		</h1>
		<a href="/explore" class="btn btn-primary">{$t('words.explore')}</a>
	</div>
{/await}
