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
	import SettingsShell from '$lib/components/SettingsShell.svelte';
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();

	let changePasswordData = $state({ oldPassword: '', newPassword: '', newPasswordConfirm: '' });

	let passwordChangeDataValid = $derived(
		changePasswordData.newPassword === changePasswordData.newPasswordConfirm &&
		changePasswordData.newPassword.length >= 8 &&
		changePasswordData.oldPassword !== changePasswordData.newPassword &&
		changePasswordData.oldPassword !== ''
	);

	const changePassword = async (e: Event) => {
		e.preventDefault();
		if (!passwordChangeDataValid) return;
		const res = await fetch('/api/v1/users/password/update', {
			method: 'PUT',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ old_password: changePasswordData.oldPassword, new_password: changePasswordData.newPassword })
		});
		if (res.status === 200) { alert($t('design.pw_changed')); window.location.assign('/account/login'); }
		else alert($t('design.pw_failed'));
	};

	let user_data = $state();
	let security_keys = $state([]);
	let totp_activated = $state(false);
	let totp_data = $state();
	let backup_code = $state();
	let has_second_step = $derived(totp_activated || security_keys.length > 0);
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

	const require_password = () => prompt($t('design.ask_password'));

	const save_password_required = async () => {
		if (!browser || user_data?.require_password === undefined) return;
		const pw = require_password();
		if (!pw) {
			user_data.require_password = !user_data.require_password;
			return;
		}
		const res = await fetch('/api/v1/users/2fa/require_password', {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ require_password: user_data.require_password, password: pw })
		});
		if (!res.ok) {
			user_data.require_password = !user_data.require_password;
			alert($t('design.pw_wrong'));
			return;
		}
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
		if (res1.status === 401) { alert($t('design.pw_wrong')); return; }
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
		if (res.status === 401) { alert($t('design.pw_wrong')); return; }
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
		if (res.status === 401) { alert($t('design.pw_wrong')); return; }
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
		if (res.status === 401) { alert($t('design.pw_wrong')); return; }
		totp_data = await res.json();
		await get_data();
	};

	const get_backup_code = async () => {
		const pw = require_password();
		if (!pw) return;
		if (!confirm($t('design.confirm_backup'))) return;
		const res = await fetch('/api/v1/users/2fa/backup_code', {
			method: 'POST',
			body: JSON.stringify({ password: pw }),
			headers: { 'Content-Type': 'application/json' }
		});
		if (res.status === 401) { alert($t('design.pw_wrong')); return; }
		backup_code = (await res.json()).code;
	};
</script>

<svelte:head>
	<title>ClassQuiz - {$t('design.set_security')}</title>
</svelte:head>

<SettingsShell>
	<h1 class="sr-only">{$t('design.set_security')}</h1>
	<section class="card flex flex-col gap-5">
		<h2 class="section-title">{$t('design.change_password')}</h2>
		<form onsubmit={changePassword} class="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
			<div class="sm:col-span-2 sm:max-w-[calc(50%-0.625rem)] xl:col-span-1 xl:max-w-none">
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
			<div class="flex flex-wrap items-center justify-between gap-4 sm:col-span-2 xl:col-span-3">
				<p class="text-secondary">{$t('design.pw_rule')}</p>
				<button type="submit" disabled={!passwordChangeDataValid} class="btn btn-primary">
					{$t('settings_page.change_password_submit')}
				</button>
			</div>
		</form>
	</section>
	{#if loading}
		<Spinner />
	{:else}
		<section class="card divide-line divide-y p-0">
			<h2 class="section-title px-5 pt-5 pb-4 sm:px-6">{$t('design.second_step')}</h2>
			<div class="flex flex-wrap items-center gap-x-6 gap-y-3 px-5 py-5 sm:px-6">
				<div class="min-w-0 flex-1 basis-72">
					<h3 class="text-lg font-bold">{$t('security_settings.totp')}</h3>
					<p class="text-secondary">{totp_activated ? $t('security_settings.totp_available') : $t('security_settings.totp_unavailable')}</p>
				</div>
				{#if totp_activated}
					<button onclick={disable_totp} class="btn btn-danger">{$t('security_settings.disable_totp')}</button>
				{:else}
					<button onclick={enable_totp} class="btn btn-primary">{$t('security_settings.enable_totp')}</button>
				{/if}
			</div>
			<div class="flex flex-wrap items-center gap-x-6 gap-y-3 px-5 py-5 sm:px-6">
				<div class="min-w-0 flex-1 basis-72">
					<h3 class="text-lg font-bold">{$t('security_settings.activate_2fa')}</h3>
					<p class="text-secondary">{!has_second_step ? $t('design.setup_first') : user_data?.require_password ? $t('security_settings.2fa_activated') : $t('security_settings.2fa_deactivated')}</p>
				</div>
				<button
					type="button"
					role="switch"
					aria-checked={has_second_step && user_data?.require_password}
					aria-label={$t('security_settings.activate_2fa')}
					disabled={!has_second_step}
					onclick={() => {
						user_data.require_password = !user_data.require_password;
						save_password_required();
					}}
					class="switch disabled:opacity-50"
					class:switch-on={has_second_step && user_data?.require_password}
				></button>
			</div>
			<div class="flex flex-wrap items-center gap-x-6 gap-y-3 px-5 py-5 sm:px-6">
				<div class="min-w-0 flex-1 basis-72">
					<h3 class="text-lg font-bold">{$t('security_settings.webauthn')}</h3>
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
			</div>
			<div class="flex flex-wrap items-center gap-x-6 gap-y-3 px-5 py-5 sm:px-6">
				<div class="min-w-0 flex-1 basis-72">
					<h3 class="text-lg font-bold">{$t('security_settings.backup_code')}</h3>
					<p class="text-secondary">{$t('design.backup_hint')}</p>
				</div>
				<button onclick={get_backup_code} class="btn btn-secondary">
					{$t('security_settings.get_backup_code')}
				</button>
			</div>
		</section>
	{/if}
</SettingsShell>

{#if totp_data}
	<TotpSetup bind:totp_data />
{/if}

{#if backup_code}
	<BackupCodes bind:backup_code />
{/if}
