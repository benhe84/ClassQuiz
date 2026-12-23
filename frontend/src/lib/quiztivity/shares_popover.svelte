<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import Spinner from '$lib/Spinner.svelte';
	import { DateTime } from 'luxon';
	import { browser } from '$app/environment';
	import SmallPopover from '$lib/components/popover/smalltop.svelte';
	import { PopoverTypes } from '$lib/components/popover/smalltop';
	import { onMount } from 'svelte';
	import { fade, fly } from 'svelte/transition';

	const { t } = getLocalization();
	interface Props {
		open?: boolean;
		id: any;
	}

	let { open = $bindable(false), id }: Props = $props();
	let popover_open = $state(false);
	const load_shares = async (): Promise<{
		id: string;
		name?: string;
		expire_in?: number;
		quiztivity: { id: string };
		user: { id: string };
	}> => {
		const res = await fetch(`/api/v1/quiztivity/${id}/shares`);
		return await res.json();
	};
	const copyToClipboard = (str) => {
		try {
			navigator.clipboard.writeText(str);
		} catch {
			console.log('Async Clipboard not supported');
			const el = document.createElement('textarea');
			el.value = str;
			el.setAttribute('readonly', '');
			el.style.position = 'absolute';
			el.style.left = '-9999px';
			document.body.appendChild(el);
			const selected =
				document.getSelection().rangeCount > 0
					? document.getSelection().getRangeAt(0)
					: false;
			el.select();
			document.execCommand('copy');
			document.body.removeChild(el);
			if (selected) {
				document.getSelection().removeAllRanges();
				document.getSelection().addRange(<Range>selected);
			}
		} finally {
			popover_open = true;
			setTimeout(() => {
				popover_open = false;
			}, 2000);
		}
	};

	const on_parent_click = (e: Event) => {
		if (e.target !== e.currentTarget) {
			return;
		}
		open = false;
	};
	const close_start_game_if_esc_is_pressed = (key: KeyboardEvent) => {
		if (key.code === 'Escape') {
			open = false;
		}
	};
	onMount(() => {
		document.body.addEventListener('keydown', close_start_game_if_esc_is_pressed);
	});
	let never_expires_checked = $state(true);
	let selected_date = $state(undefined);
	const create_share = async (e: Event) => {
		e.preventDefault();
		if (!selected_date && !never_expires_checked) {
			return;
		}
		console.log(selected_date);
		await fetch('/api/v1/quiztivity/shares/', {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify({
				name: undefined,
				quiztivity: id,
				expire_in: never_expires_checked
					? undefined
					: Math.floor(Math.abs(new Date() - new Date(selected_date)) / 1000 / 60)
			})
		});
		loaded_shares = load_shares();
	};
	let loaded_shares = $state(load_shares());

	const delete_share = async (id: string) => {
		if (!confirm('Do you really want to delete this Share?')) {
			return;
		}
		await fetch(`/api/v1/quiztivity/shares/${id}`, { method: 'DELETE' });
		loaded_shares = load_shares();
	};

	const share_available = (): boolean => {
		try {
			return browser
				? !navigator.canShare({
						title: 'title',
						url: `${window.location.origin}/quiztivity`
					})
				: false;
		} catch {
			return false;
		}
	};
	let add_shares_open = $state(false);
</script>

<SmallPopover bind:open={popover_open} type={PopoverTypes.Copy} />
<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
<div class="modal-backdrop" onclick={on_parent_click} transition:fade={{ duration: 100 }}>
	<div class="modal flex max-w-2xl flex-col gap-5" role="dialog" aria-modal="true">
		<div class="flex items-center justify-between gap-4">
			<h1 class="text-2xl font-bold">{$t('quiztivity.editor.open_shares_menu')}</h1>
			<button type="button" onclick={() => (open = false)} class="icon-btn -mr-2" aria-label={$t('words.close')}><svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 18L18 6M6 6l12 12" /></svg></button>
		</div>
		{#await loaded_shares}
			<Spinner my_20={false} />
		{:then shares}
			{#each shares as share}
				<div class="border-base flex flex-wrap items-center gap-2 border-b pb-4" in:fade|global={{ duration: 50 }}>
					<p class="min-w-0 flex-1 basis-48 font-semibold">
						{#if share.expire_in}
							{$t('quiztivity.editor.shares.expires_on', {
								date: DateTime.now()
									.plus({ minutes: share.expire_in })
									.toJSDate()
									.toLocaleString()
							})}
						{:else}
							{$t('quiztivity.editor.shares.never_expires')}
						{/if}
					</p>
					<button
						type="button"
						class="btn btn-soft"
						onclick={() => {
							copyToClipboard(
								`${window.location.origin}/quiztivity/share/${share.id}?ref=copy`
							);
						}}>{$t('design.copy_link')}</button
					>
					{#if !share_available()}
						<button
							type="button"
							class="btn btn-soft"
							onclick={() => {
								navigator.share({
									title: 'Quiztivity on ClassQuiz',
									text: 'Play this Quiztivity now on ClassQuiz!',
									url: `${window.location.origin}/quiztivity/share/${share.id}?ref=share`
								});
							}}>{$t('design.share')}</button
						>
					{/if}
					<button type="button" class="btn btn-danger" onclick={() => delete_share(share.id)}>
						{$t('words.delete')}
					</button>
				</div>
			{/each}
		{/await}
		{#if add_shares_open}
			<form class="flex flex-col gap-4" transition:fly={{ duration: 100, y: -10 }} onsubmit={create_share}>
				<label class="flex min-h-11 items-center gap-3 font-semibold">
					<input type="checkbox" class="h-5 w-5" bind:checked={never_expires_checked} />
					{$t('quiztivity.editor.shares.never_expires')}
				</label>
				{#if !never_expires_checked}
					<input type="datetime-local" class="input" aria-label={$t('design.expires')} bind:value={selected_date} />
				{/if}
				<button
					type="submit"
					class="btn btn-primary self-end"
					disabled={!selected_date && !never_expires_checked}>{$t('words.create')}</button
				>
			</form>
		{:else}
			<button type="button" class="btn btn-primary self-start" onclick={() => (add_shares_open = true)}>
				{$t('quiztivity.editor.shares.add_new_share')}
			</button>
		{/if}
	</div>
</div>
