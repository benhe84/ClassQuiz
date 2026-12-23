<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import DownloadQuiz from '$lib/components/DownloadQuiz.svelte';
	import type { QuizData } from '$lib/quiz_types';
	import { getLocalization } from '$lib/i18n';
	import { signedIn } from '$lib/stores';
	import { navbarVisible } from '$lib/stores.svelte';
	import CommandpaletteNotice from '$lib/components/popover/commandpalettenotice.svelte';
	import Fuse from 'fuse.js';
	import type { PageData } from './$types';
	import StartGamePopup from '$lib/dashboard/start_game.svelte';
	import Analytics from './Analytics.svelte';
	import QuizCover from '$lib/components/QuizCover.svelte';
	import AnswerShape from '$lib/components/AnswerShape.svelte';
	import Spinner from '$lib/Spinner.svelte';
	import { onMount } from 'svelte';

	interface Props {
		data: PageData;
	}
	let { data }: Props = $props();
	let search_term = $state('');
	let start_game = $state(null);
	let download_id: string | null = $state(null);
	const close_menus = (e: MouseEvent) => {
		document.querySelectorAll('details.menu[open]').forEach((menu) => {
			const summary = menu.querySelector('summary');
			if (!summary?.contains(e.target as Node)) menu.removeAttribute('open');
		});
	};
	signedIn.set(true);
	navbarVisible.visible = true;
	const { t } = getLocalization();
	let items_to_show = $state([]);
	let all_items: Array<any> = $state();
	let fuse;

	const getData = async () => {
		const items: any[] = [];
		for (const q of data.quizzes) items.push({ ...q, type: 'quiz' });
		for (const q of data.quiztivities) items.push({ ...q, type: 'quiztivity' });
		const f = new Fuse(items, { keys: ['title', 'description'], findAllMatches: true });
		return { items, fuse: f };
	};

	const search = () => {
		if (search_term === '') {
			items_to_show = all_items;
			return;
		}
		items_to_show = fuse.search(search_term).map((r) => r.item);
	};

	onMount(async () => {
		const { items, fuse: f } = await getData();
		all_items = items;
		items_to_show = items;
		fuse = f;
	});

	const deleteQuiz = async (to_delete: string, type: 'quiz' | 'quiztivity') => {
		if (!confirm($t('design.confirm_delete'))) return;
		if (type === 'quiz') {
			await fetch(`/api/v1/quiz/delete/${to_delete}`, { method: 'DELETE' });
		} else {
			await fetch(`/api/v1/quiztivity/${to_delete}`, { method: 'DELETE' });
		}
		window.location.reload();
	};

	let analytics_quiz_selected: undefined | QuizData = $state(undefined);
</script>

<svelte:head>
	<title>ClassQuiz - Dashboard</title>
</svelte:head>

<svelte:window onclick={close_menus} />
<Analytics bind:quiz={analytics_quiz_selected} />
<CommandpaletteNotice />

<div class="page flex flex-col gap-7">
	<div class="flex flex-wrap items-center justify-between gap-4">
		<h1 class="page-title">{$t('design.my_quizzes')}</h1>
		<div class="flex flex-wrap gap-2.5">
			<a href="/edit/files" class="btn btn-secondary">{$t('words.files_library')}</a>
			<a href="/import" class="btn btn-secondary">{$t('words.import')}</a>
			<a href="/create" class="btn btn-primary">
				<svg class="h-4.5 w-4.5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"
					><path d="M12 5v14M5 12h14" /></svg
				>
				{$t('dashboard.create_quiz')}
			</a>
		</div>
	</div>

	{#if !all_items}
		<Spinner />
	{:else if all_items.length === 0}
		<div class="card empty">
			<div class="flex gap-2">
				{#each [0, 1, 2, 3] as i}
					<span style="color: var(--answer-{['a', 'b', 'c', 'd'][i]})"
						><AnswerShape index={i} class="h-8 w-8" /></span
					>
				{/each}
			</div>
			<p class="text-lg">{$t('overview_page.no_quizzes')}</p>
			<a href="/create" class="btn btn-primary btn-lg">{$t('design.first_quiz')}</a>
		</div>
	{:else}
		<div class="flex flex-wrap items-center gap-x-5 gap-y-3">
			<input
				type="search"
				bind:value={search_term}
				oninput={search}
				placeholder={$t('dashboard.search_for_own_quizzes')}
				aria-label={$t('dashboard.search_for_own_quizzes')}
				class="input max-w-md"
			/>
			<p class="text-muted" role="status">{items_to_show.length} Quiz</p>
		</div>

		<div class="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
			{#each items_to_show as quiz (quiz.id + quiz.type)}
				<article class="card flex flex-col p-0">
					<div class="relative">
						<QuizCover
							id={quiz.id}
							cover_image={quiz.cover_image}
							class="h-24 rounded-t-[1.0625rem]"
						/>
						{#if quiz.type === 'quiztivity'}
							<span class="absolute top-4 left-4 rounded-lg bg-white px-2.5 py-1 text-sm font-bold text-[#14183a]"
								>Quiztivity</span
							>
						{/if}
					</div>
					<div class="flex flex-1 flex-col gap-1 p-5">
						<h2 class="font-sans text-lg leading-snug font-bold tracking-normal">
							{@html quiz.title}
						</h2>
						{#if quiz.type === 'quiz'}
							<p class="text-muted text-[0.9375rem]">
								{#if quiz.questions}{quiz.questions.length}
									{$t('words.question', { count: quiz.questions.length })},{/if}
								{quiz.public ? $t('words.public') : $t('words.private')}
							</p>
						{/if}
						<div class="mt-auto flex gap-2 pt-4">
							{#if quiz.type === 'quiz'}
								<button
									onclick={() => {
										start_game = quiz.id;
									}}
									class="btn btn-primary flex-1 px-3">{$t('words.start')}</button
								>
							{:else}
								<a href="/quiztivity/play?id={quiz.id}" class="btn btn-primary flex-1 px-3"
									>{$t('words.start')}</a
								>
							{/if}
							<a
								href={quiz.type === 'quiz'
									? `/edit?quiz_id=${quiz.id}`
									: `/quiztivity/edit?id=${quiz.id}`}
								class="btn btn-soft px-3.5">{$t('words.edit')}</a
							>
							<details class="menu relative" name="quizmenu">
								<summary
									class="icon-btn bg-surface-2 text-primary cursor-pointer list-none"
									aria-label={$t('design.more_actions')}
								>
									<svg class="h-5 w-5" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"
										><circle cx="4" cy="12" r="2.5" /><circle cx="12" cy="12" r="2.5" /><circle
											cx="20"
											cy="12"
											r="2.5"
										/></svg
									>
								</summary>
								<div
									class="bg-surface border-base absolute right-0 bottom-13 z-20 flex w-52 flex-col rounded-xl border p-1.5 shadow-[0_8px_24px_var(--shadow)]"
								>
									{#if quiz.type === 'quiz'}
										<a href="/view/{quiz.id}" class="menu-item">{$t('words.view')}</a>
										<button onclick={() => (analytics_quiz_selected = quiz)} class="menu-item"
											>{$t('words.stats')}</button
										>
										<button onclick={() => (download_id = quiz.id)} class="menu-item"
											>{$t('words.download')}</button
										>
									{/if}
									<button onclick={() => deleteQuiz(quiz.id, quiz.type)} class="menu-item text-danger"
										>{$t('words.delete')}</button
									>
								</div>
							</details>
						</div>
					</div>
				</article>
			{:else}
				<p class="text-secondary">{$t('design.no_match')}</p>
			{/each}
		</div>
	{/if}
</div>

{#if download_id}
	<DownloadQuiz bind:quiz_id={download_id} />
{/if}
{#if start_game !== null}
	<StartGamePopup bind:quiz_id={start_game} />
{/if}

<style>
	.menu-item {
		display: flex;
		min-height: 2.75rem;
		align-items: center;
		border-radius: 0.5rem;
		padding-inline: 0.75rem;
		text-align: left;
		font-weight: 600;
	}
	.menu-item:hover {
		background-color: var(--surface-2);
	}
	summary::-webkit-details-marker {
		display: none;
	}
</style>
