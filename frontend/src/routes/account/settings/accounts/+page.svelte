<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { onMount } from 'svelte';
	import { DateTime } from 'luxon';
	import { getLocalization } from '$lib/i18n';
	import Spinner from '$lib/Spinner.svelte';
	import SettingsShell from '$lib/components/SettingsShell.svelte';

	const { t } = getLocalization();

	interface Account {
		id: string;
		username: string;
		email: string;
		created_at: string;
		last_seen: string | null;
		quizzes: number;
		verified: boolean;
		locked: boolean;
		is_admin: boolean;
	}

	let accounts: Account[] | null = $state(null);
	let denied = $state(false);
	let error = $state('');
	let busy = $state(false);
	let search = $state('');
	let username = $state('');
	let email = $state('');
	/** Der Link für das Passwort wird nur einmal angezeigt */
	let link: { username: string; url: string } | null = $state(null);
	let copied = $state(false);
	let to_delete: Account | null = $state(null);

	let shown = $derived(
		(accounts ?? []).filter((a) =>
			`${a.username} ${a.email}`.toLowerCase().includes(search.trim().toLowerCase())
		)
	);
	const date = (value: string) => DateTime.fromISO(value).toLocaleString(DateTime.DATE_MED);

	const load = async () => {
		const res = await fetch('/api/v1/admin/users').catch(() => undefined);
		if (res?.status === 401) {
			window.location.assign('/account/login?returnTo=/account/settings/accounts');
		} else if (res?.ok) accounts = await res.json();
		else if (res?.status === 403) denied = true;
		else error = $t('design.keys_error');
	};
	onMount(load);

	const run = async (url: string, method: string, body?: object): Promise<Response | undefined> => {
		busy = true;
		error = '';
		const res = await fetch(url, {
			method,
			headers: body ? { 'Content-Type': 'application/json' } : undefined,
			body: body && JSON.stringify(body)
		}).catch(() => undefined);
		if (!res?.ok) {
			const detail = (await res?.json().catch(() => undefined))?.detail;
			error =
				detail === 'User already exists'
					? $t('design.reg_409')
					: detail === 'email invalid'
						? $t('design.reg_400')
						: detail === 'username invalid'
							? $t('design.username_rule')
							: $t('design.keys_error');
		}
		await load();
		busy = false;
		return res?.ok ? res : undefined;
	};

	const show_link = async (name: string, res: Response | undefined) => {
		if (!res) return;
		link = { username: name, url: (await res.json()).link };
		copied = false;
	};

	const create = async (e: Event) => {
		e.preventDefault();
		const name = username.trim();
		const res = await run('/api/v1/admin/users', 'POST', { username: name, email: email.trim() });
		if (res) username = email = '';
		await show_link(name, res);
	};
	const new_link = async (account: Account) => {
		link = null;
		await show_link(
			account.username,
			await run(`/api/v1/admin/users/${account.id}/password-link`, 'POST')
		);
	};
	const lock = async (account: Account) => {
		if (!account.locked && !confirm($t('design.confirm_lock', { name: account.username }))) return;
		await run(`/api/v1/admin/users/${account.id}`, 'PATCH', { locked: !account.locked });
	};
	const remove = async () => {
		const id = to_delete?.id;
		to_delete = null;
		if (id) await run(`/api/v1/admin/user/id?user_id=${id}`, 'DELETE');
	};
	const copy = async () => {
		if (!link) return;
		await navigator.clipboard.writeText(link.url);
		copied = true;
	};
</script>

<svelte:head>
	<title>ClassQuiz - {$t('design.accounts')}</title>
</svelte:head>

<svelte:window onkeydown={(e) => e.key === 'Escape' && (to_delete = null)} />

<SettingsShell>
	<h1 class="section-title">{$t('design.accounts')}</h1>
	{#if denied}
		<p class="card">{$t('design.accounts_denied')}</p>
	{:else}
		{#if error}<p class="text-danger font-semibold" role="alert">{error}</p>{/if}

		<form class="card flex flex-col gap-4 sm:p-7" data-submit onsubmit={create}>
			<h2 class="text-xl font-bold">{$t('design.new_account')}</h2>
			<div class="grid gap-4 sm:grid-cols-2">
				<div>
					<label class="label" for="new-name">{$t('words.username')}</label>
					<input
						id="new-name"
						class="input"
						minlength="3"
						maxlength="20"
						required
						autocomplete="off"
						bind:value={username}
					/>
				</div>
				<div>
					<label class="label" for="new-mail">{$t('words.email')}</label>
					<input
						id="new-mail"
						type="email"
						class="input"
						maxlength="100"
						required
						autocomplete="off"
						bind:value={email}
					/>
				</div>
			</div>
			<p class="text-secondary">{$t('design.new_account_hint')}</p>
			<button class="btn btn-primary self-start" disabled={busy}>{$t('design.create_account')}</button>
		</form>

		{#if link}
			<section class="card border-2 border-[var(--success)] sm:p-7" role="status">
				<h2 class="text-xl font-bold">{$t('design.link_for', { name: link.username })}</h2>
				<p class="text-secondary mt-1 mb-4">{$t('design.link_hint')}</p>
				<div class="flex flex-wrap gap-2.5">
					<input
						class="input min-w-0 flex-1 basis-64"
						readonly
						value={link.url}
						aria-label={$t('design.link_for', { name: link.username })}
						onfocus={(e) => e.currentTarget.select()}
					/>
					<button type="button" class="btn btn-ink" onclick={copy}
						>{copied ? $t('design.copied') : $t('design.copy_link')}</button
					>
				</div>
			</section>
		{/if}

		{#if !accounts}
			{#if !error}<Spinner />{/if}
		{:else}
			{#if accounts.length > 8}
				<input
					type="search"
					class="input"
					placeholder={$t('design.search_accounts')}
					aria-label={$t('design.search_accounts')}
					bind:value={search}
				/>
			{/if}
			<ul class="card divide-line divide-y p-0">
				{#each shown as account (account.id)}
					<li class="flex flex-wrap items-center gap-x-6 gap-y-2 px-5 py-4">
						<div class="min-w-0 flex-1 basis-64">
							<p class="flex flex-wrap items-center gap-2 text-lg font-bold">
								<span class="min-w-0 truncate">{account.username}</span>
								{#if account.is_admin}<span class="chip">{$t('design.administration')}</span>{/if}
								{#if account.locked}<span class="chip text-danger!">{$t('design.locked')}</span>{/if}
								{#if !account.verified}<span class="chip">{$t('design.unverified')}</span>{/if}
							</p>
							<p class="text-secondary truncate">{account.email}</p>
							<p class="text-secondary text-[0.9375rem]">
								{$t('design.quiz_count', { n: account.quizzes })} ·
								{account.last_seen
									? `${$t('design.last_seen')}: ${date(account.last_seen)}`
									: $t('design.never_seen')}
							</p>
						</div>
						{#if !account.is_admin}
							<div class="flex flex-wrap gap-x-5">
								<button type="button" class="link min-h-11" disabled={busy} onclick={() => new_link(account)}
									>{$t('design.password_link')}</button
								>
								<button type="button" class="link min-h-11" disabled={busy} onclick={() => lock(account)}
									>{account.locked ? $t('design.unlock') : $t('design.lock')}</button
								>
								<button
									type="button"
									class="link text-danger min-h-11"
									disabled={busy}
									onclick={() => (to_delete = account)}>{$t('words.delete')}</button
								>
							</div>
						{/if}
					</li>
				{:else}
					<li class="text-secondary px-5 py-4">{$t('design.no_account_match')}</li>
				{/each}
			</ul>
		{/if}
	{/if}
</SettingsShell>

{#if to_delete}
	<!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions -->
	<div class="modal-backdrop" onclick={(e) => e.target === e.currentTarget && (to_delete = null)}>
		<div class="modal flex flex-col gap-5" role="alertdialog" aria-modal="true" aria-labelledby="del-title">
			<h2 id="del-title" class="section-title">
				{$t('design.delete_account', { name: to_delete.username })}
			</h2>
			<p>{$t('design.delete_account_text', { n: to_delete.quizzes })}</p>
			<div class="flex flex-wrap justify-end gap-2.5">
				<!-- svelte-ignore a11y_autofocus -->
				<button type="button" class="btn btn-secondary" autofocus onclick={() => (to_delete = null)}
					>{$t('design.cancel')}</button
				>
				<button type="button" class="btn btn-danger" onclick={remove}
					>{$t('design.delete_forever')}</button
				>
			</div>
		</div>
	</div>
{/if}
