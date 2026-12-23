<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { onMount } from 'svelte';
	import { getLocalization } from '$lib/i18n';
	import { fly } from 'svelte/transition';
	import confetti from 'canvas-confetti';
	import { answer_colors } from '$lib/answer_style';

	const { t } = getLocalization();

	interface Props {
		data: any;
		username?: any;
		show_final_results: boolean;
	}

	let { data = $bindable(), username, show_final_results }: Props = $props();

	let player_names = $derived(
		Object.keys(data).sort((a, b) => {
			const scoreA = parseFloat(data[a]) || 0;
			const scoreB = parseFloat(data[b]) || 0;
			return scoreB - scoreA;
		})
	);

	let player_count_or_five = $derived(
		player_names.length >= 5 ? 5 : player_names.length
	);

	const podium = [
		'background-color: #ffb020; color: #14183a',
		'background-color: #ffffff; color: #14183a',
		'background-color: #ff7a8a; color: #14183a'
	];

	onMount(() => {
		setTimeout(() => {
			confetti({
				particleCount: 200,
				spread: 160,
				colors: answer_colors,
				disableForReducedMotion: true
			});
		}, player_count_or_five * 1200 - 800);
	});
</script>

{#if show_final_results}
	<div class="stage dark flex min-h-dvh w-full flex-col items-center gap-10 px-4 pt-24 pb-36">
		<h1 class="text-5xl font-extrabold lg:text-7xl">{$t('design.final')}</h1>

		<ol class="flex w-full max-w-3xl flex-col gap-3">
			{#each player_names as player, i}
				{#if i <= player_count_or_five - 1}
					<li
						in:fly|global={{
							y: -60,
							delay: player_count_or_five * 1200 - (i + 1) * 1000,
							duration: 400
						}}
						class="flex items-center gap-5 rounded-2xl px-6 {i < 3
							? 'py-5 text-2xl lg:text-4xl'
							: 'bg-surface py-4 text-xl lg:text-2xl'}"
						style={podium[i] ?? ''}
					>
						<span class="w-8 font-extrabold">{i + 1}</span>
						<span class="min-w-0 flex-1 truncate font-bold">{player}</span>
						<strong class="tabular-nums">{data[player]}</strong>
					</li>
				{/if}
			{/each}
		</ol>

		{#if data[username] !== undefined}
			<div class="fixed inset-x-0 bottom-0 flex justify-center p-4">
				<div class="w-full max-w-md rounded-2xl bg-white px-6 py-4 text-center text-[#14183a]">
					<p class="text-2xl font-extrabold">
						{$t('play_page.your_place', { place: player_names.indexOf(username) + 1 })}
					</p>
					<p>{$t('play_page.your_score', { score: data[username] })}</p>
				</div>
			</div>
		{/if}
	</div>
{/if}
