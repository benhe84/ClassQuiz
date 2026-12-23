<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { alertModal } from '$lib/stores';
	import { navbarVisible } from '$lib/stores.svelte';
	import AuthCard from '$lib/components/AuthCard.svelte';
	import { getLocalization } from '$lib/i18n';
	import VerifiedBadge from './verified_badge.svelte';
	import StartWindow from './start_window.svelte';
	import SelectMethod from './select_method.svelte';
	import PasswordComponent from './password_component.svelte';
	import WebauthnComponent from './webauthn_component.svelte';
	import BackupComponent from './backup_component.svelte';
	import TotpComponent from './totp_component.svelte';
	import { browserSupportsWebAuthn } from '@simplewebauthn/browser';

	const { t } = getLocalization();
	navbarVisible.visible = true;

	let { data } = $props();
	let { verified } = data;

	let session_data = $state({});
	let step = $state(0);
	let selected_method = $state(null);
	let done = $state(false);

	const redirect_back = (done_var: boolean) => {
		if (done_var) {
			setTimeout(() => {
				window.location.reload();
			}, 100);
		}
	};
	let alertModalOpen = false;
	$effect(() => {
		redirect_back(done);
	});

	alertModal.subscribe((data) => {
		if (!alertModalOpen && data.open) {
			alertModalOpen = true;
		}
		if (alertModalOpen && !data.open) {
			window.location.reload();
		}
	});

	const check_auto = (stp: number) => {
		if (stp === 1) {
			if (!browserSupportsWebAuthn()) {
				for (let i = 0; i < session_data.step_1.length; i++) {
					if (session_data.step_1[i] === 'PASSKEY') {
						session_data.step_1.splice(i, 1);
					}
				}
				session_data.step_1 = session_data.step_1;
			}
			if (session_data.step_1.length === 1) {
				selected_method = session_data.step_1[0];
			}
		}
		if (stp === 2) {
			if (!browserSupportsWebAuthn()) {
				for (let i = 0; i < session_data.step_2.length; i++) {
					if (session_data.step_2[i] === 'PASSKEY') {
						session_data.step_2.splice(i, 1);
					}
				}
				session_data.step_2 = session_data.step_2;
			}
			if (session_data.step_2.length === 1) {
				selected_method = session_data.step_2[0];
			}
		}
	};
	$effect(() => check_auto(step));
</script>

<svelte:head>
	<title>ClassQuiz - Login</title>
</svelte:head>

{#snippet footer()}
	{$t('login_page.already_have_account')}
	<a href="/account/register" class="link">{$t('words.register')}</a>
{/snippet}

<AuthCard
	title={$t('login_page.welcome_back')}
	subtitle={step === 0 ? $t('login_page.login_or_create_account') : ''}
	footer={import.meta.env.VITE_REGISTRATION_DISABLED ? undefined : footer}
>
	{#if verified}
		<VerifiedBadge />
	{/if}
	{#if step === 0}
		<StartWindow bind:session_data bind:step />
	{:else if selected_method === null}
		<SelectMethod {session_data} {step} bind:selected_method />
	{:else if selected_method === 'PASSWORD'}
		<PasswordComponent {session_data} bind:done bind:step bind:selected_method />
	{:else if selected_method === 'PASSKEY'}
		<WebauthnComponent {session_data} bind:done bind:step bind:selected_method />
	{:else if selected_method === 'BACKUP'}
		<BackupComponent {session_data} bind:done bind:step bind:selected_method />
	{:else if selected_method === 'TOTP'}
		<TotpComponent {session_data} bind:done bind:step bind:selected_method />
	{/if}
</AuthCard>
