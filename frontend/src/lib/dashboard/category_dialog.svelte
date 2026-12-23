<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { fade } from 'svelte/transition';
	import { invalidateAll } from '$app/navigation';
	import { getLocalization } from '$lib/i18n';
	import CategoryInput from '$lib/components/CategoryInput.svelte';

	let { quiz = $bindable() } = $props();
	const { t } = getLocalization();

	let category: string | null = $state(quiz.category);
	let busy = $state(false);
	let error = $state(false);

	const close = () => (quiz = null);

	const save = async (e: Event) => {
		e.preventDefault();
		busy = true;
		error = false;
		const res = await fetch(`/api/v1/quiz/category/${quiz.id}`, {
			method: 'PATCH',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ category })
		}).catch(() => undefined);
		if (res?.ok) {
			await invalidateAll();
			close();
		} else {
			error = true;
			busy = false;
		}
	};
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && close()} />

<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
<div
	class="modal-backdrop"
	onclick={(e) => e.target === e.currentTarget && close()}
	transition:fade={{ duration: 100 }}
>
	<form
		class="modal flex flex-col gap-5"
		role="dialog"
		aria-modal="true"
		aria-labelledby="category-title"
		data-submit
		onsubmit={save}
	>
		<h1 id="category-title" class="section-title">
			<label for="category-dialog">{$t('design.set_category')}</label>
		</h1>
		<p class="font-semibold [overflow-wrap:anywhere]">{@html quiz.title}</p>
		<div><CategoryInput id="category-dialog" bind:value={category} /></div>
		{#if error}
			<p class="text-danger font-semibold" role="alert">{$t('design.save_error')}</p>
		{/if}
		<div class="flex flex-wrap justify-end gap-2.5">
			<button type="button" class="btn btn-secondary" onclick={close}>{$t('words.close')}</button>
			<button class="btn btn-primary" disabled={busy}>{$t('words.save')}</button>
		</div>
	</form>
</div>
