<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import { DateTime } from 'luxon';
	import { UAParser } from 'ua-parser-js';
	import Spinner from '$lib/Spinner.svelte';
	import { onMount } from 'svelte';
	const { t } = getLocalization();

	let user = $state(null);
	let sessions = $state([]);
	let this_session = $state(null);
	let api_keys = $state([]);
	let loading = $state(true);
	let changePasswordData = $state({ oldPassword: '', newPassword: '', newPasswordConfirm: '' });

	let passwordChangeDataValid = $derived(
		changePasswordData.newPassword === changePasswordData.newPasswordConfirm &&
		changePasswordData.newPassword.length >= 8 &&
		changePasswordData.oldPassword !== changePasswordData.newPassword &&
		changePasswordData.oldPassword !== ''
	);

	const formatDate = (date: string) => DateTime.fromISO(date).toLocaleString(DateTime.DATETIME_MED);

	const getFormattedUserAgent = (userAgent: string) => {
		const r = new UAParser(userAgent).getResult();
		return `${r.browser.name} ${r.browser.version} (${r.os.name})`;
	};

	onMount(async () => {
		const [userRes, sessionsRes, sessionRes, keysRes] = await Promise.all([
			fetch('/api/v1/users/me'),
			fetch('/api/v1/users/sessions/list'),
			fetch('/api/v1/users/session'),
			fetch('/api/v1/users/api_keys')
		]);
		if (userRes.status !== 200) { window.location.assign('/account/login?returnTo=/account/settings'); return; }
		user = await userRes.json();
		if (sessionsRes.status === 200) sessions = await sessionsRes.json();
		if (sessionRes.status === 200) this_session = await sessionRes.json();
		if (keysRes.status === 200) api_keys = await keysRes.json();
		loading = false;
	});

	const changePassword = async (e: Event) => {
		e.preventDefault();
		if (!passwordChangeDataValid) return;
		const res = await fetch('/api/v1/users/password/update', {
			method: 'PUT',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ old_password: changePasswordData.oldPassword, new_password: changePasswordData.newPassword })
		});
		if (res.status === 200) { alert('Passwort geändert'); window.location.assign('/account/login'); }
		else alert('Passwortänderung fehlgeschlagen');
	};

	const add_api_key = async () => {
		await fetch('/api/v1/users/api_keys', { method: 'POST' });
		const res = await fetch('/api/v1/users/api_keys');
		if (res.status === 200) api_keys = await res.json();
	};

	const delete_api_key = async (key: string) => {
		if (!confirm('API-Schlüssel wirklich löschen?')) return;
		await fetch(`/api/v1/users/api_keys?api_key=${key}`, { method: 'DELETE' });
		const res = await fetch('/api/v1/users/api_keys');
		if (res.status === 200) api_keys = await res.json();
	};

	const deleteSession = async (session_id: string) => {
		const res = await fetch(`/api/v1/users/sessions/${session_id}`, { method: 'DELETE' });
		if (res.status === 200) window.location.reload();
	};
</script>

<svelte:head>
	<title>ClassQuiz - Einstellungen</title>
</svelte:head>

{#if loading}
	<Spinner />
{:else if user}
	<div class="page page-narrow flex flex-col gap-10">
		<header class="flex flex-wrap items-center gap-5">
			<img class="bg-surface-2 h-24 w-24 rounded-2xl object-cover" src="/api/v1/users/avatar" alt="" />
			<div class="min-w-0 flex-1">
				<h1 class="page-title truncate">{user.username}</h1>
				<p class="text-secondary truncate">{user.email}</p>
			</div>
		</header>

		<nav class="flex flex-wrap gap-2.5" aria-label={$t('words.settings')}>
			<a href="/account/settings/security" class="btn btn-secondary">{$t('settings_page.security_settings')}</a>
			<a href="/account/settings/avatar" class="btn btn-secondary">{$t('settings_page.change_avatar')}</a>
			<a href="/user/{user.id}" class="btn btn-secondary">{$t('design.public_profile')}</a>
			<a href="/account/controllers" class="btn btn-secondary">Controller</a>
		</nav>

		<section class="flex flex-col gap-4">
			<h2 class="section-title">{$t('design.change_password')}</h2>
			<form onsubmit={changePassword} class="card grid gap-5 sm:grid-cols-2">
				<div class="sm:col-span-2 sm:max-w-[calc(50%-0.625rem)]">
					<label class="label" for="old_pw">{$t('settings_page.old_password')}</label>
					<input id="old_pw" type="password" autocomplete="current-password" bind:value={changePasswordData.oldPassword} class="input" />
				</div>
				<div>
					<label class="label" for="new_pw">{$t('settings_page.new_password')}</label>
					<input id="new_pw" type="password" autocomplete="new-password" bind:value={changePasswordData.newPassword} class="input" />
				</div>
				<div>
					<label class="label" for="new_pw2">{$t('settings_page.repeat_password')}</label>
					<input id="new_pw2" type="password" autocomplete="new-password" bind:value={changePasswordData.newPasswordConfirm} class="input" />
				</div>
				<div class="flex flex-wrap items-center justify-between gap-4 sm:col-span-2">
					<p class="text-secondary">{$t('design.pw_rule')}</p>
					<button type="submit" disabled={!passwordChangeDataValid} class="btn btn-primary">
						{$t('settings_page.change_password_submit')}
					</button>
				</div>
			</form>
		</section>

		<section class="flex flex-col gap-4">
			<h2 class="section-title">{$t('design.sessions')}</h2>
			<ul class="card divide-line divide-y p-0">
				{#each sessions as session}
					<li class="flex flex-wrap items-center gap-x-4 gap-y-2 px-5 py-4">
						<div class="min-w-0 flex-1 basis-64">
							<p class="font-bold">{getFormattedUserAgent(session.user_agent)}</p>
							<p class="text-secondary text-[0.9375rem]">
								{$t('design.last_seen')}: {formatDate(session.last_seen)}
							</p>
						</div>
						{#if session.id === this_session?.id}
							<span class="text-success font-bold">{$t('design.this_device')}</span>
						{:else}
							<button onclick={() => deleteSession(session.id)} class="btn btn-danger">
								{$t('words.logout')}
							</button>
						{/if}
					</li>
				{/each}
			</ul>
		</section>

		<section class="flex flex-col gap-4">
			<div class="flex flex-wrap items-center justify-between gap-3">
				<h2 class="section-title">{$t('design.api_keys')}</h2>
				<button onclick={add_api_key} class="btn btn-secondary">{$t('design.add')}</button>
			</div>
			{#if api_keys.length > 0}
				<ul class="card divide-line divide-y p-0">
					{#each api_keys as key}
						<li class="flex items-center justify-between gap-4 px-5 py-3">
							<code class="min-w-0 text-[0.9375rem] break-all">{key.key}</code>
							<button onclick={() => delete_api_key(key.key)} class="btn btn-danger">
								{$t('words.delete')}
							</button>
						</li>
					{/each}
				</ul>
			{:else}
				<p class="text-secondary">{$t('design.no_keys')}</p>
			{/if}
		</section>
	</div>
{/if}
