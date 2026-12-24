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
	import { invalidateAll } from '$app/navigation';
	import Fuse from 'fuse.js';
	import type { PageData } from './$types';
	import CategoryDialog from '$lib/dashboard/category_dialog.svelte';
	import ShareDialog from '$lib/dashboard/share_dialog.svelte';
	import StartGamePopup from '$lib/dashboard/start_game.svelte';
	import Analytics from './Analytics.svelte';
	import QuizCover from '$lib/components/QuizCover.svelte';
	import AnswerShape from '$lib/components/AnswerShape.svelte';

	interface Props {
		data: PageData;
	}
	let { data }: Props = $props();
	let search_term = $state('');
	let start_game = $state(null);
	let category_quiz = $state(null);
	let share_quiz = $state(null);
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

	const PAGE_SIZE = 20;
	type Filter = 'all' | 'public' | 'private' | 'shared' | 'quiztivity';
	let filter: Filter = $state('all');
	// null: alle, '': ohne Kategorie
	let category: string | null = $state(null);
	let sort: 'edited' | 'played' | 'title' = $state('edited');
	let visible_count = $state(PAGE_SIZE);

	const plain = (html: string | null) => (html ?? '').replace(/<[^>]*>/g, '');

	let all_items = $derived([
		...data.quizzes.map((q) => ({ ...q, type: 'quiz', edited: q.updated_at })),
		...data.quiztivities.map((q) => ({ ...q, type: 'quiztivity', edited: q.created_at }))
	]);
	let fuse = $derived(
		new Fuse(all_items, { keys: ['title', 'description', 'category', 'owner'], threshold: 0.3, ignoreLocation: true })
	);
	let filters = $derived([
		{ id: 'all', label: $t('design.filter_all') },
		{ id: 'public', label: $t('words.public') },
		{ id: 'private', label: $t('words.private') },
		...(data.quizzes.some((q) => q.access !== 'owner')
			? [{ id: 'shared', label: $t('design.shared_filter') }]
			: []),
		...(data.quiztivities.length > 0 ? [{ id: 'quiztivity', label: 'Quiztivity' }] : [])
	] as { id: Filter; label: string }[]);

	let categories = $derived.by(() => {
		const counts = new Map<string, number>();
		for (const q of data.quizzes) {
			if (q.category) counts.set(q.category, (counts.get(q.category) ?? 0) + 1);
		}
		return [...counts].sort(([a], [b]) => a.localeCompare(b, undefined, { numeric: true }));
	});
	let uncategorized = $derived(data.quizzes.filter((q) => !q.category).length);
	$effect(() => {
		// Die gewählte Kategorie gibt es nicht mehr, zum Beispiel nach dem Ändern des letzten Quiz
		const exists = category ? categories.some(([name]) => name === category) : uncategorized > 0;
		if (category !== null && !exists) category = null;
	});

	const matches_filter = (item) => {
		if (category !== null && (item.type !== 'quiz' || (item.category ?? '') !== category)) return false;
		if (filter === 'all') return true;
		if (filter === 'quiztivity') return item.type === 'quiztivity';
		if (filter === 'shared') return item.type === 'quiz' && item.access !== 'owner';
		return item.type === 'quiz' && item.public === (filter === 'public');
	};
	let matching = $derived.by(() => {
		const term = search_term.trim();
		// Bei einer Suche bestimmt die Trefferqualität die Reihenfolge
		if (term) return fuse.search(term).map((r) => r.item).filter(matches_filter);
		const items = all_items.filter(matches_filter);
		if (sort === 'title')
			return items.sort((a, b) => plain(a.title).localeCompare(plain(b.title), undefined, { numeric: true }));
		const key = sort === 'played' ? 'last_played' : 'edited';
		return items.sort((a, b) => (b[key] ?? '').localeCompare(a[key] ?? ''));
	});
	let items_to_show = $derived(matching.slice(0, visible_count));

	const format_date = (date: string) => new Date(date).toLocaleDateString([], { dateStyle: 'medium' });

	const edit_link = (quiz) =>
		quiz.type === 'quiz' ? `/edit?quiz_id=${quiz.id}` : `/quiztivity/edit?id=${quiz.id}`;

	const deleteQuiz = async (to_delete: string, type: 'quiz' | 'quiztivity') => {
		if (!confirm($t('design.confirm_delete'))) return;
		if (type === 'quiz') {
			await fetch(`/api/v1/quiz/delete/${to_delete}`, { method: 'DELETE' });
		} else {
			await fetch(`/api/v1/quiztivity/${to_delete}`, { method: 'DELETE' });
		}
		window.location.reload();
	};

	const duplicate = async (quiz) => {
		const res = await fetch(`/api/v1/quiz/duplicate/${quiz.id}`, {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ title: `${quiz.title} (${$t('design.copy_suffix')})` })
		});
		if (res.ok) window.location.assign(`/edit?quiz_id=${(await res.json()).id}`);
		else alert($t(res.status === 409 ? 'design.storage_full' : 'design.save_error'));
	};

	const leave = async (quiz) => {
		if (!confirm($t('design.confirm_leave'))) return;
		const me = await (await fetch('/api/v1/users/me')).json();
		const res = await fetch(`/api/v1/shares/${quiz.id}/${me.id}`, { method: 'DELETE' });
		if (res.ok) await invalidateAll();
		else alert($t('design.save_error'));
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
		<a
			href="/create"
			class="btn btn-primary h-12 w-12 px-0 sm:hidden"
			aria-label={$t('dashboard.create_quiz')}
		>
			<svg class="h-5.5 w-5.5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" /></svg>
		</a>
		<div class="flex w-full gap-2.5 max-sm:[&>.btn]:flex-1 sm:w-auto sm:flex-wrap">
			<a href="/edit/files" class="btn btn-secondary">{$t('words.files_library')}</a>
			<a href="/import" class="btn btn-secondary">{$t('words.import')}</a>
			<a href="/create" class="btn btn-primary hidden sm:inline-flex">
				<svg class="h-4.5 w-4.5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"
					><path d="M12 5v14M5 12h14" /></svg
				>
				{$t('dashboard.create_quiz')}
			</a>
		</div>
	</div>

	{#if all_items.length === 0}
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
		<div class="flex flex-wrap items-center gap-3">
			<input
				type="search"
				bind:value={search_term}
				oninput={() => (visible_count = PAGE_SIZE)}
				placeholder={$t('dashboard.search_for_own_quizzes')}
				aria-label={$t('dashboard.search_for_own_quizzes')}
				class="input w-full sm:w-auto sm:min-w-60 sm:max-w-sm sm:flex-1"
			/>
			<div class="flex flex-wrap gap-1.5" role="group" aria-label={$t('design.visibility')}>
				{#each filters as option}
					<button
						type="button"
						aria-pressed={filter === option.id}
						class="btn px-4 {filter === option.id ? 'btn-ink' : 'btn-secondary'}"
						onclick={() => {
							filter = option.id;
							visible_count = PAGE_SIZE;
						}}>{option.label}</button
					>
				{/each}
			</div>
			{#if categories.length > 0}
				<select
					bind:value={category}
					onchange={() => (visible_count = PAGE_SIZE)}
					aria-label={$t('design.category')}
					class="input w-full font-semibold sm:w-auto sm:max-w-64"
				>
					<option value={null}>{$t('design.all_categories')}</option>
					{#each categories as [name, count] (name)}
						<option value={name}>{name} ({count})</option>
					{/each}
					{#if uncategorized > 0}
						<option value="">{$t('design.no_category')} ({uncategorized})</option>
					{/if}
				</select>
			{/if}
			<label class="flex items-center gap-2.5 md:ml-auto">
				<span class="text-secondary">{$t('design.sort')}</span>
				<select bind:value={sort} disabled={search_term.trim() !== ''} class="input w-auto font-semibold disabled:opacity-50">
					<option value="edited">{$t('design.sort_edited')}</option>
					<option value="played">{$t('design.sort_played')}</option>
					<option value="title">{$t('design.sort_title')}</option>
				</select>
			</label>
		</div>

		<ul class="card divide-line divide-y p-0">
			{#each items_to_show as quiz (quiz.id + quiz.type)}
				<li class="flex items-center gap-3 px-3 py-3 sm:gap-4 sm:px-4">
					<QuizCover
						id={quiz.id}
						cover_image={quiz.cover_image}
						compact
						class="h-12 w-12 shrink-0 rounded-xl sm:h-14 sm:w-14"
					/>
					<div class="min-w-0 flex-1">
						<h2 class="line-clamp-2 font-sans leading-snug font-bold tracking-normal [overflow-wrap:anywhere] sm:text-lg">
							{@html quiz.title}
						</h2>
						<p class="text-muted flex flex-wrap items-center gap-x-2 gap-y-1 text-[0.9375rem]">
							{#if quiz.type === 'quiz'}
								<span>
									{quiz.question_count}
									{$t('words.question', { count: quiz.question_count })},
									{quiz.public ? $t('words.public') : $t('words.private')}
								</span>
								{#if quiz.category}
									<span class="chip max-w-full [overflow-wrap:anywhere]">{quiz.category}</span>
								{/if}
								{#if quiz.access !== 'owner'}
									<span class="[overflow-wrap:anywhere]"
										>{$t(quiz.access === 'edit' ? 'design.shared_edit' : 'design.shared_use', {
											name: quiz.owner
										})}</span
									>
								{:else if quiz.share_count > 0}
									<span>{$t('design.shared_count', { n: quiz.share_count })}</span>
								{/if}
							{:else}
								Quiztivity
							{/if}
						</p>
					</div>
					{#if quiz.type === 'quiz'}
						<p class="text-muted hidden w-36 shrink-0 text-[0.9375rem] lg:block">
							{$t('design.last_played')}
							<span class="block font-semibold text-[var(--text-primary)]">
								{quiz.last_played ? format_date(quiz.last_played) : $t('design.not_played')}
							</span>
						</p>
					{/if}
					<div class="flex shrink-0 gap-1 sm:gap-2">
						{#snippet start_label()}
							<svg class="h-5 w-5 sm:hidden" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"
								><path d="M7 4l13 8-13 8z" /></svg
							>
							<span class="sr-only sm:not-sr-only">{$t('words.start')}</span>
						{/snippet}
						{#if quiz.type === 'quiz'}
							<button
								onclick={() => (start_game = quiz.id)}
								class="btn btn-primary min-h-12 w-12 px-0 sm:min-h-11 sm:w-auto sm:px-5"
								>{@render start_label()}</button
							>
						{:else}
							<a
								href="/quiztivity/play?id={quiz.id}"
								class="btn btn-primary min-h-12 w-12 px-0 sm:min-h-11 sm:w-auto sm:px-5"
								>{@render start_label()}</a
							>
						{/if}
						{#if quiz.access !== 'use'}
							<a href={edit_link(quiz)} class="btn btn-soft hidden px-3.5 md:inline-flex"
								>{$t('words.edit')}</a
							>
						{:else}
							<a href="/view/{quiz.id}" class="btn btn-soft hidden px-3.5 md:inline-flex"
								>{$t('words.view')}</a
							>
						{/if}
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
							class="bg-surface border-base absolute right-0 top-12 z-20 flex w-52 flex-col rounded-xl border p-1.5 shadow-[0_8px_24px_var(--shadow)]"
						>
							{#if quiz.access !== 'use'}
								<a href={edit_link(quiz)} class="menu-item md:hidden!">{$t('words.edit')}</a>
							{/if}
								{#if quiz.type === 'quiz'}
								<a href="/view/{quiz.id}" class="menu-item">{$t('words.view')}</a>
								<button onclick={() => (analytics_quiz_selected = quiz)} class="menu-item"
									>{$t('words.stats')}</button
								>
								{#if quiz.access === 'owner'}
									<button onclick={() => (share_quiz = quiz)} class="menu-item"
										>{$t('design.share')}</button
									>
								{/if}
								<button onclick={() => duplicate(quiz)} class="menu-item"
									>{$t('design.duplicate_quiz')}</button
								>
								<a href="/worksheet/{quiz.id}" class="menu-item">{$t('design.worksheet')}</a>
								{#if quiz.access !== 'use'}
									<button onclick={() => (category_quiz = quiz)} class="menu-item"
										>{$t('design.set_category')}</button
									>
								{/if}
								<button onclick={() => (download_id = quiz.id)} class="menu-item"
									>{$t('words.download')}</button
								>
							{/if}
							{#if quiz.type === 'quiz' && quiz.access !== 'owner'}
								<button onclick={() => leave(quiz)} class="menu-item text-danger"
									>{$t('design.leave_share')}</button
								>
							{:else}
								<button onclick={() => deleteQuiz(quiz.id, quiz.type)} class="menu-item text-danger"
									>{$t('words.delete')}</button
								>
							{/if}
						</div>
					</details>
					</div>
				</li>
			{:else}
				<li class="text-secondary px-5 py-12 text-center">{$t('design.no_match')}</li>
			{/each}
		</ul>

		<div class="flex flex-wrap items-center justify-between gap-3">
			<p class="text-muted" role="status">
				{$t('design.shown_of', { n: items_to_show.length, total: matching.length })}
			</p>
			{#if matching.length > visible_count}
				<button type="button" class="btn btn-secondary" onclick={() => (visible_count += PAGE_SIZE)}>
					{$t('design.load_more')}
				</button>
			{/if}
		</div>
	{/if}
</div>

{#if download_id}
	<DownloadQuiz bind:quiz_id={download_id} />
{/if}
{#if category_quiz}
	<CategoryDialog bind:quiz={category_quiz} />
{/if}
{#if share_quiz}
	<ShareDialog bind:quiz={share_quiz} />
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
