<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';

	import TeamRanking from '$lib/components/TeamRanking.svelte';
	import type { TeamScore } from '$lib/teams';

	const { t } = getLocalization();

	interface Props {
		scores: Record<string, number>;
		question_results: Array<{
			username: string;
			answer: string;
			right: boolean;
			time_taken: number;
			score: number;
		}>;
		username: string;
		is_voting?: boolean;
		team_scores?: TeamScore[];
		my_team?: number | null;
	}

	let {
		scores = $bindable(),
		question_results,
		username,
		is_voting = false,
		team_scores = [],
		my_team = null
	}: Props = $props();

	// Diese Komponente wird pro Frage genau einmal erzeugt: Punkte der Runde einmalig addieren
	const round_scores: Record<string, number> = {};
	for (const r of question_results) {
		round_scores[r.username] = (round_scores[r.username] ?? 0) + (r.score ?? 0);
	}
	const total_scores: Record<string, number> = { ...scores };
	for (const [name, points] of Object.entries(round_scores)) {
		total_scores[name] = (Number(total_scores[name]) || 0) + points;
	}
	scores = total_scores;

	const ranking = Object.entries(total_scores).sort((a, b) => b[1] - a[1]);
	const my_rank = ranking.findIndex(([name]) => name === username) + 1;
	const my_result = question_results.find((r) => r.username === username);
	const good = is_voting || Boolean(my_result?.right);
	// Beim Zuordnen und beim Lückentext gibt es auch Punkte für einzelne Teile
	const partly = !good && (my_result?.score ?? 0) > 0;
	const gap = my_rank > 1 ? ranking[0][1] - total_scores[username] : 0;
</script>

<div class="flex min-h-dvh w-full flex-col px-6 py-10 {good ? 'bg-[#0f766e]' : 'bg-[#14183a]'} text-white">
	<div class="mx-auto flex w-full max-w-sm flex-1 flex-col gap-8">
		<div class="flex flex-col items-center gap-4 text-center" role="status">
			<svg viewBox="0 0 24 24" class="h-28 w-28" aria-hidden="true">
				{#if good}
					<path d="M3 1h18a2 2 0 0 1 2 2v18a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V3a2 2 0 0 1 2-2z" fill="#fff" />
					<path d="M6.5 12.5l3.8 3.8 7.4-8.2" fill="none" stroke="#0f766e" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />
				{:else if partly}
					<path d="M3 1h18a2 2 0 0 1 2 2v18a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V3a2 2 0 0 1 2-2z" fill="#ffb020" />
					<path d="M6 12h12" fill="none" stroke="#14183a" stroke-width="2.6" stroke-linecap="round" />
				{:else}
					<path d="M8 1h8v7h7v8h-7v7H8v-7H1V8h7z" fill="#ff7a8a" transform="rotate(45 12 12)" />
				{/if}
			</svg>
			<h1 class="text-5xl font-extrabold">
				{is_voting ? $t('design.thanks') : good ? $t('design.correct') : partly ? $t('design.partly') : $t('design.wrong')}
			</h1>
			{#if (good || partly) && !is_voting}
				<p class="text-xl">{$t('design.you_get', { points: round_scores[username] ?? 0 })}</p>
			{/if}
		</div>

		{#if team_scores.length > 0}
			<section class="flex flex-col gap-3 rounded-[1.4rem] bg-white p-5 text-[#14183a]">
				<h2 class="font-sans text-xl font-bold tracking-normal">{$t('design.team_ranking')}</h2>
				<TeamRanking scores={team_scores} {my_team} />
			</section>
		{/if}
		{#if ranking.length > 0}
			<div class="flex flex-col gap-4 rounded-[1.4rem] bg-white p-5 text-[#14183a]">
				<h2 class="font-sans text-xl font-bold tracking-normal">{$t('design.leaderboard')}</h2>
				<ol class="flex flex-col gap-1.5 text-lg">
					{#each ranking.slice(0, 3) as [name, score], i}
						<li
							class="flex gap-4 rounded-xl px-3.5 py-3 {name === username
								? 'bg-[#14183a] text-white'
								: ''}"
						>
							<strong class="w-4">{i + 1}</strong>
							<span class="min-w-0 flex-1 truncate"
								>{name}{name === username ? ` (${$t('design.you')})` : ''}</span
							>
							<strong class="tabular-nums">{score}</strong>
						</li>
					{/each}
				</ol>
				{#if my_rank > 0}
					<p class="text-[#3c4166]">
						{#if my_rank === 1}
							{$t('design.you_lead')}
						{:else if my_rank <= 3}
							{$t('design.to_first', { points: gap })}
						{:else}
							{$t('design.your_rank', { rank: my_rank })}
						{/if}
					</p>
				{/if}
			</div>
		{/if}
		<p class="mt-auto text-center text-lg">{$t('design.look_up')}</p>
	</div>
</div>
