<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import Spinner from '$lib/Spinner.svelte';
	import { browser } from '$app/environment';
	import { onMount } from 'svelte';
	import { startRegistration } from '@simplewebauthn/browser';
	import TotpSetup from './totp_setup.svelte';
	import BackupCodes from './backup_codes.svelte';
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();

	let user_data = $state();
	let security_keys = $state([]);
	let totp_activated = $state(false);
	let totp_data = $state();
	let backup_code = $state();
	let loading = $state(true);

	const get_data = async () => {
		const [r1, r2, r3] = await Promise.all([
			fetch('/api/v1/users/me'),
			fetch('/api/v1/users/webauthn/list'),
			fetch('/api/v1/users/2fa/totp')
		]);
		user_data = await r1.json();
		security_keys = await r2.json();
		totp_activated = (await r3.json()).activated;
		loading = false;
	};

	onMount(get_data);

	const require_password = () => prompt('Bitte Passwort eingeben');

	const save_password_required = async () => {
		if (!browser || user_data?.require_password === undefined) return;
		const pw = require_password();
		const res = await fetch('/api/v1/users/2fa/require_password', {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ require_password: user_data.require_password, password: pw })
		});
		user_data.require_password = (await res.json()).require_password;
	};

	const add_security_key = async () => {
		const pw = require_password();
		if (!pw) return;
		const res1 = await fetch('/api/v1/users/webauthn/add_key_init', {
			method: 'POST',
			body: JSON.stringify({ password: pw }),
			headers: { 'Content-Type': 'application/json' }
		});
		if (res1.status === 401) { alert('Passwort wahrscheinlich falsch'); return; }
		if (!res1.ok) throw Error('Response not ok');
		const resp_data = await res1.json();
		try {
			resp_data.authenticatorSelection.authenticatorAttachment = 'cross-platform';
			const attResp = await startRegistration({ optionsJSON: resp_data });
			await fetch('/api/v1/users/webauthn/add_key', {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify(attResp)
			});
		} catch (e) { throw e; }
		await get_data();
	};

	const remove_security_key = async (key_id: number) => {
		const pw = require_password();
		if (!pw) return;
		const res = await fetch(`/api/v1/users/webauthn/key/${key_id}`, {
			method: 'DELETE',
			body: JSON.stringify({ password: pw }),
			headers: { 'Content-Type': 'application/json' }
		});
		if (res.status === 401) { alert('Passwort wahrscheinlich falsch'); return; }
		await get_data();
	};

	const disable_totp = async () => {
		const pw = require_password();
		if (!pw) return;
		const res = await fetch('/api/v1/users/2fa/totp', {
			method: 'DELETE',
			body: JSON.stringify({ password: pw }),
			headers: { 'Content-Type': 'application/json' }
		});
		if (res.status === 401) { alert('Passwort wahrscheinlich falsch'); return; }
		await get_data();
	};

	const enable_totp = async () => {
		const pw = require_password();
		if (!pw) return;
		const res = await fetch('/api/v1/users/2fa/totp', {
			method: 'POST',
			body: JSON.stringify({ password: pw }),
			headers: { 'Content-Type': 'application/json' }
		});
		if (res.status === 401) { alert('Passwort wahrscheinlich falsch'); return; }
		totp_data = await res.json();
		await get_data();
	};

	const get_backup_code = async () => {
		const pw = require_password();
		if (!pw) return;
		if (!confirm('Der alte Backup-Code wird dabei gelöscht. Fortfahren?')) return;
		const res = await fetch('/api/v1/users/2fa/backup_code', {
			method: 'POST',
			body: JSON.stringify({ password: pw }),
			headers: { 'Content-Type': 'application/json' }
		});
		if (res.status === 401) { alert('Passwort wahrscheinlich falsch'); return; }
		backup_code = (await res.json()).code;
	};
</script>

<svelte:head>
	<title>ClassQuiz - Sicherheitseinstellungen</title>
</svelte:head>

{#if loading}
	<Spinner />
{:else}
	<div class="page page-narrow flex flex-col gap-7">
		<div>
			<a href="/account/settings" class="link">{$t('words.settings')}</a>
			<h1 class="page-title mt-2">{$t('settings_page.security_settings')}</h1>
		</div>
		<div class="card divide-line divide-y p-0">
			<section class="flex flex-wrap items-center gap-x-6 gap-y-3 px-5 py-5 sm:px-6">
				<div class="min-w-0 flex-1 basis-72">
					<h2 class="font-sans text-lg font-bold tracking-normal">{$t('security_settings.totp')}</h2>
					<p class="text-secondary">{totp_activated ? $t('security_settings.totp_available') : $t('security_settings.totp_unavailable')}</p>
				</div>
				{#if totp_activated}
					<button onclick={disable_totp} class="btn btn-danger">{$t('security_settings.disable_totp')}</button>
				{:else}
					<button onclick={enable_totp} class="btn btn-primary">{$t('security_settings.enable_totp')}</button>
				{/if}
			</section>
			<section class="flex flex-wrap items-center gap-x-6 gap-y-3 px-5 py-5 sm:px-6">
				<div class="min-w-0 flex-1 basis-72">
					<h2 class="font-sans text-lg font-bold tracking-normal">{$t('security_settings.activate_2fa')}</h2>
					<p class="text-secondary">{user_data?.require_password ? $t('security_settings.2fa_activated') : $t('security_settings.2fa_deactivated')}</p>
				</div>
				<button
					type="button"
					role="switch"
					aria-checked={user_data?.require_password}
					aria-label={$t('security_settings.activate_2fa')}
					disabled={!totp_activated}
					onclick={() => {
						user_data.require_password = !user_data.require_password;
						save_password_required();
					}}
					class="switch disabled:opacity-50"
					class:switch-on={user_data?.require_password}
				></button>
			</section>
			<section class="flex flex-wrap items-center gap-x-6 gap-y-3 px-5 py-5 sm:px-6">
				<div class="min-w-0 flex-1 basis-72">
					<h2 class="font-sans text-lg font-bold tracking-normal">{$t('security_settings.webauthn')}</h2>
					<p class="text-secondary">{security_keys.length > 0 ? $t('security_settings.webauthn_available') : $t('security_settings.webauthn_unavailable')}</p>
					{#each security_keys as key, i}
						<div class="mt-2 flex items-center gap-4">
							<span class="font-semibold">{$t('design.security_key')} {i + 1}</span>
							<button onclick={() => remove_security_key(key.id)} class="btn btn-danger">
								{$t('words.delete')}
							</button>
						</div>
					{/each}
				</div>
				<button onclick={add_security_key} class="btn btn-secondary">
					{$t('security_settings.add_security_key')}
				</button>
			</section>
			<section class="flex flex-wrap items-center gap-x-6 gap-y-3 px-5 py-5 sm:px-6">
				<div class="min-w-0 flex-1 basis-72">
					<h2 class="font-sans text-lg font-bold tracking-normal">{$t('security_settings.backup_code')}</h2>
					
				</div>
				<button onclick={get_backup_code} class="btn btn-secondary">
					{$t('security_settings.get_backup_code')}
				</button>
			</section>
		</div>
	</div>
{/if}

{#if totp_data}
	<TotpSetup bind:totp_data />
{/if}

{#if backup_code}
	<BackupCodes bind:backup_code />
{/if}
