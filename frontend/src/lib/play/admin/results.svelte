<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import VotingResults from './voting_results.svelte';
	import { flip } from 'svelte/animate';
	import { fly } from 'svelte/transition';
	import { onMount } from 'svelte';
	import { getLocalization } from '$lib/i18n';
	import type { Question } from '$lib/quiz_types';
	import { QuizQuestionType } from '$lib/quiz_types';

	const { t } = getLocalization();

	interface Props {
		data: any;
		question: Question;
		new_data: Array<{
			username: string;
			answer: string;
			right: boolean;
			time_taken: number;
			score: number;
		}>;
	}

	let { data = $bindable(), question, new_data }: Props = $props();

	// let data_by_username = {};

	const group_username_by_score = (new_d: any[]): object => {
		let ret_data = {};
		for (const i of new_data) {
			ret_data[i.username] = i.score;
		}
		return ret_data;
	};
	let score_by_username = $derived(group_username_by_score(new_data));

	let player_names = $derived(Object.keys(data).sort((a, b) => {
		const scoreA = parseFloat(data[a]) || 0;
		const scoreB = parseFloat(data[b]) || 0;
		return scoreB - scoreA;
	}));

	if (JSON.stringify(data) === '{}') {
		for (const i of new_data) {
			data[i.username] = 0;
		}
	}

	let show_new_score_clicked = $state(false);

	const show_new_score = () => {
		for (const i of player_names) {
			if (isNaN(data[i])) {
				data[i] = 0;
			}
			data[i] = (score_by_username[i] ?? 0) + data[i];
		}
		for (const i of new_data) {
			if (!data[i.username]) {
				data[i.username] = score_by_username[i.username];
			}
		}
		show_new_score_clicked = true;
		setTimeout(() => {
			data = data;
		}, 800);
	};

	onMount(() => {
		setTimeout(show_new_score, 1000);
	});

	// https://svelte.dev/repl/96a58afdea2248a5b7e489160ffba887?version=3.44.2
</script>

<div class="mx-auto grid w-full max-w-7xl flex-1 content-center gap-12 lg:grid-cols-2 lg:gap-16">
	<section class="flex flex-col gap-5">
		<h2 class="text-3xl font-bold">{$t('design.leaderboard')}</h2>
		<ol class="flex flex-col gap-2.5">
			{#each player_names.slice(0, 5) as player, i (player)}
				<li
					animate:flip={{ duration: 400 }}
					class="flex items-center gap-5 rounded-2xl px-6 py-4 text-2xl {i === 0
						? 'bg-white text-[#14183a]'
						: 'bg-surface'}"
				>
					<span class="w-7 font-extrabold">{i + 1}</span>
					<span class="min-w-0 flex-1 truncate font-bold">{player}</span>
					{#if show_new_score_clicked && score_by_username[player]}
						<span in:fly|global={{ x: 60 }} class="text-xl tabular-nums opacity-80"
							>+{score_by_username[player]}</span
						>
					{/if}
					<strong class="tabular-nums">{data[player]}</strong>
				</li>
			{/each}
		</ol>
	</section>
	{#if [QuizQuestionType.ABCD, QuizQuestionType.VOTING, QuizQuestionType.TEXT].includes(question.type)}
		<section class="flex flex-col gap-5">
			<h2 class="text-3xl font-bold">{@html question.question}</h2>
			<VotingResults data={new_data} {question} />
		</section>
	{/if}
</div>
