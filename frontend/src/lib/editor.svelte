<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { dataSchema } from '$lib/yupSchemas';
	import type { EditorData, Question } from './quiz_types';
	import Sidebar from '$lib/editor/sidebar.svelte';
	import SettingsCard from '$lib/editor/settings-card.svelte';
	import MobileNav from '$lib/editor/mobile_nav.svelte';
	import QuizCard from '$lib/editor/card.svelte';
	import Spinner from './Spinner.svelte';
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();

	let schemaInvalid = $state(false);
	let yupErrorMessage = $state('');

	interface Props {
		data: EditorData;
		quiz_id: string | null;
	}
	let { data = $bindable(), quiz_id }: Props = $props();
	let selected_question = $state(-1);

	const validateInput = async (data: EditorData) => {
		try {
			await dataSchema.validate(data, { abortEarly: false });
			schemaInvalid = false;
			yupErrorMessage = '';
		} catch (err) {
			schemaInvalid = true;
			yupErrorMessage = err.errors ? err.errors[0] : '';
		}
	};

	$effect(() => { validateInput(data); });

	let edit_id: string = $state();
	let confirm_to_leave = true;

	const getEditID = async () => {
		let res: Response;
		if (quiz_id === null) {
			res = await fetch(`/api/v1/editor/start?edit=false`, { method: 'POST' });
		} else {
			res = await fetch(`/api/v1/editor/start?edit=true&quiz_id=${quiz_id}`, { method: 'POST' });
		}
		if (res.status === 200) {
			const json = await res.json();
			edit_id = json.token;
		} else {
			alert($t('design.save_error'));
		}
	};

	const confirmUnload = (event: BeforeUnloadEvent) => {
		if (!confirm_to_leave) return;
		event.preventDefault();
		event.returnValue = $t('design.leave_editor');
		localStorage.setItem('edit_game', JSON.stringify(data));
		return 'unload';
	};

	const send = (check_changes: boolean) => {
		const params = new URLSearchParams({ edit_id });
		if (check_changes && data.updated_at) params.set('last_change', data.updated_at);
		return fetch(`/api/v1/editor/finish?${params}`, {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify(data)
		});
	};

	const saveQuiz = async (e: Event) => {
		e.preventDefault();
		if (schemaInvalid) return;
		let res = await send(true);
		// Jemand anderes hat das Quiz gespeichert, seit es hier geöffnet wurde
		if (res.status === 409) {
			if (!confirm($t('design.edit_conflict'))) return;
			res = await send(false);
		}
		if (res.ok) {
			confirm_to_leave = false;
			window.location.href = '/dashboard';
		} else {
			alert($t('design.save_error'));
		}
	};
</script>

<svelte:window onbeforeunload={confirmUnload} />

{#await getEditID()}
	<Spinner />
{:then _}
	<form
		onsubmit={saveQuiz}
		onkeydown={(e) => {
			// Die Eingabetaste in einem Feld soll nicht speichern und den Editor schließen
			if (e.key === 'Enter' && e.target instanceof HTMLInputElement) e.preventDefault();
		}}
		class="flex min-h-screen flex-col"
	>
		<header
			class="bg-surface border-base sticky top-0 z-30 flex flex-wrap items-center gap-x-5 gap-y-2 border-b px-4 py-2.5 sm:px-6"
		>
			<a href="/dashboard" class="link py-2" aria-label={$t('words.back')}>
				<svg class="h-6 w-6 sm:hidden" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" /></svg>
				<span class="hidden sm:inline">{$t('words.back')}</span></a
			>
			<p class="font-display min-w-0 flex-1 truncate text-xl font-bold">
				{@html data.title || $t('dashboard.create_quiz')}
			</p>
			{#if schemaInvalid}
				<p class="text-danger order-last w-full font-semibold sm:order-none sm:w-auto" role="status">
					{$t(yupErrorMessage)}
				</p>
			{/if}
			<button type="submit" disabled={schemaInvalid} class="btn btn-primary">
				{$t('words.save')}
			</button>
		</header>

		<div class="mx-auto grid w-full max-w-[90rem] flex-1 items-start lg:grid-cols-[18rem_1fr]">
			<Sidebar bind:data bind:selected_question />
			<div class="min-w-0 px-4 pt-4 pb-32 sm:px-6 lg:py-6">
				{#if selected_question === -1 || !data.questions[selected_question]}
					<SettingsCard bind:data bind:edit_id />
				{:else}
					{#key selected_question}
						<QuizCard bind:data bind:selected_question bind:edit_id />
					{/key}
				{/if}
			</div>
		</div>
		<MobileNav bind:data bind:selected_question />
	</form>
{/await}
