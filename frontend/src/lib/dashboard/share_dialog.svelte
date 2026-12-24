<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { onMount } from 'svelte';
	import { fade } from 'svelte/transition';
	import { invalidateAll } from '$app/navigation';
	import { getLocalization } from '$lib/i18n';

	interface Share {
		user_id: string;
		username: string;
		can_edit: boolean;
	}

	let { quiz = $bindable() } = $props();
	const { t } = getLocalization();
	const url = `/api/v1/shares/${quiz.id}`;

	let shares: Share[] = $state([]);
	let name = $state('');
	let can_edit = $state(false);
	let busy = $state(true);
	let error = $state('');

	const close = () => {
		quiz = null;
		invalidateAll();
	};

	const load = async () => {
		const res = await fetch(url).catch(() => undefined);
		if (res?.ok) shares = await res.json();
		else error = 'design.share_error';
		busy = false;
	};
	onMount(load);

	const save = async (user: string, edit: boolean) => {
		busy = true;
		error = '';
		const res = await fetch(url, {
			method: 'PUT',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ user, can_edit: edit })
		}).catch(() => undefined);
		if (res?.ok) {
			shares = await res.json();
		} else {
			error =
				res?.status === 422
					? 'design.share_unknown'
					: res?.status === 400
						? 'design.share_self'
						: 'design.share_error';
		}
		busy = false;
		return res?.ok ?? false;
	};

	const add = async (e: Event) => {
		e.preventDefault();
		if (name.trim() && (await save(name.trim(), can_edit))) name = '';
	};

	const remove = async (share: Share) => {
		busy = true;
		error = '';
		const res = await fetch(`${url}/${share.user_id}`, { method: 'DELETE' }).catch(() => undefined);
		if (res?.ok) shares = shares.filter((s) => s.user_id !== share.user_id);
		else error = 'design.share_error';
		busy = false;
	};
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && close()} />

<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
<div
	class="modal-backdrop"
	onclick={(e) => e.target === e.currentTarget && close()}
	transition:fade={{ duration: 100 }}
>
	<div class="modal flex flex-col gap-5" role="dialog" aria-modal="true" aria-labelledby="share-title">
		<div>
			<h1 id="share-title" class="section-title">{$t('design.share_quiz')}</h1>
			<p class="mt-1 font-semibold [overflow-wrap:anywhere]">{@html quiz.title}</p>
		</div>

		<form class="flex flex-col gap-4" onsubmit={add}>
			<div>
				<label class="label" for="share-name">{$t('login_page.email_or_username')}</label>
				<input id="share-name" class="input" bind:value={name} autocomplete="off" />
			</div>
			<fieldset class="grid gap-3 sm:grid-cols-2">
				<legend class="label">{$t('design.share_what')}</legend>
				{#each [{ value: false, title: 'design.share_use', hint: 'design.share_use_hint' }, { value: true, title: 'design.share_edit', hint: 'design.share_edit_hint' }] as option}
					<button
						type="button"
						aria-pressed={can_edit === option.value}
						onclick={() => (can_edit = option.value)}
						class="flex flex-col items-start rounded-2xl border-2 p-4 text-left transition {can_edit ===
						option.value
							? 'bg-primary-soft border-[var(--link)]'
							: 'border-base hover:bg-surface-2'}"
					>
						<span class="font-bold">{$t(option.title)}</span>
						<span class="text-secondary text-[0.9375rem]">{$t(option.hint)}</span>
					</button>
				{/each}
			</fieldset>
			{#if error}<p class="text-danger font-semibold" role="alert">{$t(error)}</p>{/if}
			<button class="btn btn-primary" disabled={busy || !name.trim()}>{$t('design.share')}</button>
		</form>

		{#if shares.length > 0}
			<section>
				<h2 class="label">{$t('design.shared_with')}</h2>
				<ul class="divide-line divide-y">
					{#each shares as share (share.user_id)}
						<li class="flex flex-wrap items-center gap-2.5 py-2.5">
							<span class="min-w-0 flex-1 basis-32 font-semibold [overflow-wrap:anywhere]"
								>{share.username}</span
							>
							<select
								class="input w-auto"
								aria-label="{$t('design.share_what')} {share.username}"
								disabled={busy}
								value={share.can_edit ? 'edit' : 'use'}
								onchange={(e) => save(share.username, e.currentTarget.value === 'edit')}
							>
								<option value="use">{$t('design.share_use')}</option>
								<option value="edit">{$t('design.share_edit')}</option>
							</select>
							<button type="button" class="btn btn-danger" disabled={busy} onclick={() => remove(share)}
								>{$t('words.kick')}</button
							>
						</li>
					{/each}
				</ul>
			</section>
		{/if}
		<button type="button" class="btn btn-secondary self-end" onclick={close}>{$t('words.close')}</button>
	</div>
</div>
