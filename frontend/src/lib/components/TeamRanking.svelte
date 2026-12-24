<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { flip } from 'svelte/animate';
	import { getLocalization } from '$lib/i18n';
	import AnswerShape from '$lib/components/AnswerShape.svelte';
	import { answer_style } from '$lib/answer_style';
	import { sort_teams, type TeamScore } from '$lib/teams';

	interface Props {
		scores: TeamScore[];
		my_team?: number | null;
		class?: string;
	}
	let { scores, my_team = null, class: css = 'text-lg' }: Props = $props();
	const { t } = getLocalization();

	let ranking = $derived(sort_teams(scores));
	// Teams mit gleicher Punktzahl teilen sich den Platz
	const place = (score: number) => ranking.findIndex((s) => s.score === score) + 1;
</script>

<ol class="flex flex-col gap-2.5 {css}">
	{#each ranking as entry (entry.team)}
		<li
			animate:flip={{ duration: 400 }}
			class="flex items-center gap-[0.7em] rounded-2xl px-[0.9em] py-[0.6em]"
			style={answer_style(null, entry.team)}
		>
			<span class="w-[1em] font-extrabold">{place(entry.score)}</span>
			<AnswerShape index={entry.team} class="h-[1.1em] w-[1.1em]" />
			<span class="min-w-0 flex-1 font-bold"
				>{$t(`design.team_${entry.team}`)}{entry.team === my_team ? ` (${$t('design.your_team')})` : ''}</span
			>
			<strong class="tabular-nums">{entry.score}</strong>
		</li>
	{/each}
</ol>
