<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { captcha_enabled } from '$lib/config';
	import { fade } from 'svelte/transition';
	import Spinner from '$lib/Spinner.svelte';
	import { onMount } from 'svelte';
	import { createTippy } from 'svelte-tippy';
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();
	let { quiz_id = $bindable() } = $props();
	let captcha_selected = $state(false);
	let selected_game_mode = $state('kahoot');
	let loading = $state(false);
	let custom_field = $state('');
	let cqcs_enabled = $state(false);
	let randomized_answers = $state(false);
	let teams = $state(0);
	const tippy = createTippy({ arrow: true, animation: 'perspective-subtle', placement: 'top-start', allowHTML: true });

	onMount(() => {
		const ls_data = localStorage.getItem('custom_field');
		custom_field = ls_data ? ls_data : '';
		document.body.addEventListener('keydown', (key) => {
			if (key.code === 'Escape') quiz_id = null;
		});
	});

	const start_game = async (id: string) => {
		loading = true;
		localStorage.setItem('custom_field', custom_field);
		const cqcs_parsed = cqcs_enabled ? 'True' : 'False';
		const rand_parsed = randomized_answers ? 'True' : 'False';
		const captcha_param = captcha_enabled && captcha_selected ? 'True' : 'False';
		const res = await fetch(
			`/api/v1/quiz/start/${id}?captcha_enabled=${captcha_param}&game_mode=${selected_game_mode}&custom_field=${encodeURIComponent(custom_field)}&cqcs_enabled=${cqcs_parsed}&randomize_answers=${rand_parsed}&teams=${teams}`,
			{ method: 'POST' }
		);
		if (res.status !== 200) {
			alert('Spiel konnte nicht gestartet werden.');
			window.location.assign('/account/login?returnTo=/dashboard');
		} else {
			const data = await res.json();
			window.location.assign(`/admin?token=${data.game_id}&pin=${data.game_pin}&connect=1&cqc_code=${data.cqc_code}`);
		}
	};

	const on_parent_click = (e: Event) => {
		if (e.target === e.currentTarget) quiz_id = null;
	};
</script>

<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
<div class="modal-backdrop" transition:fade|global={{ duration: 150 }} onclick={on_parent_click}>
	<div class="modal flex max-w-2xl flex-col gap-6 sm:p-7" role="dialog" aria-modal="true">
		<div class="flex items-center justify-between gap-4">
			<h2 class="text-2xl font-bold">{$t('start_game.start_game')}</h2>
			<button type="button" onclick={() => (quiz_id = null)} class="icon-btn -mr-2" aria-label={$t('words.close')}>
				<svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 18L18 6M6 6l12 12" /></svg>
			</button>
		</div>

		<div class="grid gap-3 sm:grid-cols-2">
			<button
				type="button"
				aria-pressed={selected_game_mode === 'kahoot'}
				onclick={() => (selected_game_mode = 'kahoot')}
				class="flex flex-col items-start rounded-2xl border-2 p-4 text-left transition {selected_game_mode === 'kahoot'
					? 'bg-primary-soft border-[var(--link)]'
					: 'border-base hover:bg-surface-2'}"
			>
				<span class="block text-lg font-bold">{$t('words.normal')}</span>
				<span class="text-secondary mt-1 block text-[0.9375rem]">{$t('start_game.normal_mode_description')}</span>
			</button>
			<button
				type="button"
				aria-pressed={selected_game_mode === 'normal'}
				onclick={() => (selected_game_mode = 'normal')}
				class="flex flex-col items-start rounded-2xl border-2 p-4 text-left transition {selected_game_mode === 'normal'
					? 'bg-primary-soft border-[var(--link)]'
					: 'border-base hover:bg-surface-2'}"
			>
				<span class="block text-lg font-bold">{$t('start_game.old_school_mode')}</span>
				<span class="text-secondary mt-1 block text-[0.9375rem]">{$t('start_game.old_school_mode_description')}</span>
			</button>
		</div>

		<fieldset>
			<legend class="label">{$t('design.team_mode')}</legend>
			<div class="flex flex-wrap gap-1.5">
				{#each [0, 2, 3, 4] as count}
					<button
						type="button"
						aria-pressed={teams === count}
						onclick={() => (teams = count)}
						class="btn px-4 {teams === count ? 'btn-ink' : 'btn-secondary'}"
						>{count ? $t('design.team_count', { n: count }) : $t('design.team_off')}</button
					>
				{/each}
			</div>
			{#if teams}
				<p class="text-secondary mt-2 text-[0.9375rem]">{$t('design.team_hint')}</p>
			{/if}
		</fieldset>

		<div>
			<label class="label" for="custom_field">{$t('design.optional_field')}</label>
			<input id="custom_field" bind:value={custom_field} class="input" aria-describedby="custom_hint" />
			<p id="custom_hint" class="text-secondary mt-1.5 text-[0.9375rem]">
				{$t('design.optional_hint')}
			</p>
		</div>

		<div class="flex flex-col gap-1">
			<label class="flex min-h-11 cursor-pointer items-center justify-between gap-4">
				<span>{$t('design.random_answers')}</span>
				<span class="switch" class:switch-on={randomized_answers}
					><input type="checkbox" bind:checked={randomized_answers} class="sr-only" /></span
				>
			</label>
			<label class="flex min-h-11 cursor-pointer items-center justify-between gap-4">
				<span><a
						href="/controller"
						target="_blank"
						class="link"
						use:tippy={{ content: 'Kleine Hardware-Geräte zum Spielen von ClassQuiz.' }}
						>ClassQuiz-Controller</a
					></span>
				<span class="switch" class:switch-on={cqcs_enabled}
					><input type="checkbox" bind:checked={cqcs_enabled} class="sr-only" /></span
				>
			</label>
			{#if captcha_enabled}
			<label class="flex min-h-11 cursor-pointer items-center justify-between gap-4">
				<span>Captcha</span>
				<span class="switch" class:switch-on={captcha_selected}
					><input type="checkbox" bind:checked={captcha_selected} class="sr-only" /></span
				>
			</label>
				{#if captcha_selected}
					<p class="text-secondary text-[0.9375rem]" in:fade|global>
						{$t('start_game.captcha_message')}
					</p>
				{/if}
			{/if}
		</div>

		<button
			type="button"
			disabled={loading}
			onclick={() => start_game(quiz_id)}
			class="btn btn-primary btn-lg w-full"
		>
			{#if loading}<Spinner my_20={false} />{:else}{$t('start_game.start_game')}{/if}
		</button>
	</div>
</div>
