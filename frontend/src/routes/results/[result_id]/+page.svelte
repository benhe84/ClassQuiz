<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import RichText from '$lib/components/RichText.svelte';
	import type { PageData } from './$types';
	import AnswerMatrix from './answer_matrix.svelte';
	import RepeatQuestions from './repeat_questions.svelte';
	import TeamRanking from '$lib/components/TeamRanking.svelte';
	import { get_team_scores } from '$lib/teams';
	import QuestionOverview from './question_overview.svelte';
	import { get_hardest, get_question_stats } from './stats';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();
	let result = $derived(data.results);
	let stats = $derived(result ? get_question_stats(result.questions, result.answers) : []);
	let hardest = $derived(get_hardest(stats));
	let scores = $derived(
		Object.values(result?.player_scores ?? {}).map((score) => parseInt(String(score)) || 0)
	);
	let average = $derived(
		scores.length ? Math.round(scores.reduce((sum, v) => sum + v, 0) / scores.length) : 0
	);

	let team_scores = $derived(get_team_scores(result?.teams ?? {}, result?.player_scores ?? {}));

	const delete_result = async () => {
		if (!confirm($t('design.confirm_result'))) return;
		const res = await fetch(`/api/v1/results/${result.id}`, { method: 'DELETE' });
		if (res.ok) window.location.assign('/results');
		else alert($t('design.save_error'));
	};
</script>

<svelte:head>
	<title>ClassQuiz - {$t('words.results')}</title>
</svelte:head>

{#if !result}
	<div class="page page-narrow empty my-auto">
		<h1 class="page-title">{$t('design.no_result')}</h1>
		<a href="/results" class="btn btn-primary">{$t('words.results')}</a>
	</div>
{:else}
	<div class="page flex flex-col gap-7">
		<header class="flex flex-wrap items-end justify-between gap-4">
			<div class="min-w-0">
				<a href="/results" class="link">{$t('words.results')}</a>
				<h1 class="page-title mt-2 [overflow-wrap:anywhere]">{@html result.title}</h1>
				<p class="text-secondary mt-1">
					{new Date(result.timestamp).toLocaleString([], { dateStyle: 'long', timeStyle: 'short' })},
					{scores.length}
					{$t('results_page.player_count')},
					{$t('design.average_points', { n: average })}
				</p>
				{#if result.anonymized || result.anonymize_date}
					<p class="text-muted mt-1 text-[0.9375rem]">
						{result.anonymized
							? $t('design.anonymized')
							: $t('design.anonymize_at', {
									date: new Date(result.anonymize_date).toLocaleDateString([], { dateStyle: 'long' })
								})}
					</p>
				{/if}
			</div>
			<div class="flex flex-wrap gap-2.5">
				<a href="/api/v1/results/export/{result.id}" class="btn btn-secondary">{$t('design.excel')}</a>
				<button type="button" class="btn btn-danger" onclick={delete_result}
					>{$t('design.delete_result')}</button
				>
			</div>
		</header>

		{#if hardest !== null}
			<section
				class="stage dark flex flex-wrap items-center gap-x-8 gap-y-2 rounded-2xl px-6 py-5 sm:px-7"
			>
				<div class="min-w-0 flex-1 basis-80">
					<h2 class="text-secondary font-sans text-base font-medium tracking-normal">
						{$t('design.discuss_again', { n: hardest + 1 })}
					</h2>
					<p class="font-display text-xl font-bold [overflow-wrap:anywhere] sm:text-2xl">
						<RichText text={result.questions[hardest].question} />
					</p>
				</div>
				<p class="text-lg font-bold text-[#ffb020]">
					{$t('design.hardest_text', {
						right: stats[hardest].right,
						total: stats[hardest].total
					})}
				</p>
			</section>
		{/if}

		{#if team_scores.length > 0}
			<section class="flex max-w-xl flex-col gap-4">
				<h2 class="section-title">{$t('design.team_ranking')}</h2>
				<TeamRanking scores={team_scores} />
				<p class="text-secondary">{$t('design.team_average')}</p>
			</section>
		{/if}

		<AnswerMatrix
			teams={result.teams ?? {}}
			scores={result.player_scores ?? {}}
			custom_field={result.custom_field_data ?? {}}
			questions={result.questions}
			answers={result.answers}
			{hardest}
		/>

		<RepeatQuestions
			result_id={result.id}
			title={result.title}
			questions={result.questions}
			{stats}
		/>

		<section class="mt-3 flex flex-col gap-4">
			<h2 class="section-title">{$t('words.question', { count: 2 })}</h2>
			<QuestionOverview questions={result.questions} answers={result.answers} />
		</section>
	</div>
{/if}
