<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import type { PageData } from './$types';
	import { getLocalization } from '$lib/i18n';
	import { onMount } from 'svelte';
	import { signedIn } from '$lib/stores';
	import QuizCover from '$lib/components/QuizCover.svelte';
	import StartGamePopup from '$lib/dashboard/start_game.svelte';

	const { t } = getLocalization();
	let start_game = $state(null);

	onMount(() => {
		document.body.addEventListener('keydown', (key) => {
			if (key.code === 'Escape') start_game = null;
		});
	});

	interface Props { data: PageData; }
	let { data }: Props = $props();
</script>

<svelte:head>
	<title>ClassQuiz - {data.user.username ? `@${data.user.username}` : 'Nicht gefunden'}</title>
</svelte:head>

<div class="page flex flex-col gap-8">
	{#if data.user.username === undefined}
		<div class="card empty">
			<h1 class="section-title">{$t('public_user_page.user_not_found')}</h1>
			<a href="/explore" class="btn btn-primary">{$t('words.explore')}</a>
		</div>
	{:else}
		<header class="flex items-center gap-5">
			<img
				src="/api/v1/users/avatar/{data.user.id}"
				alt=""
				class="bg-surface-2 h-20 w-20 shrink-0 rounded-2xl object-cover sm:h-24 sm:w-24"
			/>
			<div class="min-w-0">
				<h1 class="page-title truncate">@{data.user.username}</h1>
				<p class="text-secondary mt-1">
					{$t('public_user_page.joined_on', {
						date: new Date(data.user.created_at).toLocaleDateString()
					})}, {data.quizzes.length} Quiz
				</p>
			</div>
		</header>

		{#if data.quizzes.length === 0}
			<div class="card empty"><p>{$t('public_user_page.no_original_quizzes')}</p></div>
		{:else}
			<div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
				{#each data.quizzes as quiz}
					<article class="card flex flex-col overflow-hidden p-0">
						<QuizCover id={quiz.id} cover_image={quiz.cover_image} />
						<div class="flex flex-1 flex-col gap-1.5 p-5">
							<h2 class="font-sans text-lg leading-snug font-bold tracking-normal">
								{@html quiz.title}
							</h2>
							{#if quiz.description}
								<p class="text-secondary line-clamp-2">{@html quiz.description}</p>
							{/if}
							<div class="mt-auto flex gap-2 pt-4">
								{#if $signedIn}
									<button
										onclick={() => {
											start_game = quiz.id;
										}}
										class="btn btn-primary flex-1">{$t('words.start')}</button
									>
								{/if}
								<a href="/view/{quiz.id}" class="btn btn-soft flex-1">{$t('words.view')}</a>
								{#if $signedIn}
									<a
										href="/api/v1/eximport/{quiz.id}"
										aria-label={$t('words.download')}
										title={$t('words.download')}
										class="icon-btn bg-surface-2"
									>
										<svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"
											><path d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" /></svg
										>
									</a>
								{/if}
							</div>
						</div>
					</article>
				{/each}
			</div>
		{/if}
	{/if}
</div>

{#if start_game !== null}
	<StartGamePopup bind:quiz_id={start_game} />
{/if}
