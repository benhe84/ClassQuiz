<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import AnswerShape from '$lib/components/AnswerShape.svelte';

	import { answer_style } from '$lib/answer_style';

	const { t } = getLocalization();

	interface Props {
		title: string;
		description: string;
		cover_image: string | undefined;
		team?: number | null;
	}

	let { title, description, cover_image, team = null }: Props = $props();
</script>

<div class="bg-base flex min-h-dvh w-full flex-col items-center justify-center gap-7 px-6 py-12 text-center">
	<div class="flex gap-3" aria-hidden="true">
		{#each ['a', 'b', 'c', 'd'] as letter, i}
			<span class="hop" style="color: var(--answer-{letter}); animation-delay: {i * 0.15}s"
				><AnswerShape index={i} class="h-9 w-9" /></span
			>
		{/each}
	</div>
	<div class="flex flex-col gap-2">
		<h1 class="text-5xl font-extrabold">{$t('design.you_are_in')}</h1>
		<p class="text-secondary text-xl" role="status">{$t('design.wait_start')}</p>
	</div>
	{#if team !== null}
		<p
			class="flex items-center gap-3 rounded-2xl px-6 py-4 text-2xl font-extrabold"
			style={answer_style(null, team)}
			role="status"
		>
			<AnswerShape index={team} class="h-8 w-8" />
			{$t(`design.team_${team}`)}
		</p>
	{/if}
	{#if cover_image}
		<img
			class="max-h-48 rounded-2xl object-contain"
			src="/api/v1/storage/download/{cover_image}"
			alt=""
		/>
	{/if}
	<div class="max-w-md">
		<p class="text-xl font-bold">{@html title}</p>
		{#if description}<p class="text-secondary mt-1">{@html description}</p>{/if}
	</div>
</div>

<style>
	.hop {
		animation: hop 1.6s ease-in-out infinite;
	}
	@keyframes hop {
		0%,
		60%,
		100% {
			transform: translateY(0);
		}
		30% {
			transform: translateY(-10px);
		}
	}
</style>
