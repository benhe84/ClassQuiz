<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import AuthCard from '$lib/components/AuthCard.svelte';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();
	let { data } = $props();
	let { token }: { token: string } = data;
	let isSubmitting = $state(false);
	interface PasswordData {
		password1: string;
		password2: string;
	}
	let passwordData: PasswordData = $state({
		password1: '',
		password2: ''
	});
	let passwordsValid = $derived(
		passwordData.password1 === passwordData.password2 && passwordData.password1.length >= 8
	);

	const submit = async (e: Event) => {
		e.preventDefault();
		if (!passwordsValid) {
			return;
		}
		isSubmitting = true;
		const response = await fetch('/api/v1/users/reset-password', {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify({
				password: passwordData.password1,
				token
			})
		});
		const data = await response.json();
		if (response.status === 200) {
			window.location.assign('/account/login');
		} else {
			alert(data.detail);
		}
		isSubmitting = false;
	};
</script>

<svelte:head>
	<title>ClassQuiz - Reset your Password</title>
</svelte:head>


{#snippet footer()}
	<a href="/account/login" class="link">{$t('design.back_login')}</a>
{/snippet}

<AuthCard title={$t('password_reset_page.reset_password')} subtitle={$t('design.pw_rule')} {footer}>
	<form onsubmit={submit} class="flex flex-col gap-5">
		<div>
			<label for="password1" class="label">{$t('words.password')}</label>
			<input id="password1" bind:value={passwordData.password1} name="password1" type="password" class="input" autocomplete="new-password" />
		</div>
		<div>
			<label for="password2" class="label">{$t('words.repeat_password')}</label>
			<input id="password2" bind:value={passwordData.password2} name="password2" type="password" class="input" autocomplete="new-password" />
		</div>
		<button class="btn btn-primary btn-lg w-full" disabled={!passwordsValid || isSubmitting} type="submit">
			{$t('words.submit')}
		</button>
	</form>
</AuthCard>
