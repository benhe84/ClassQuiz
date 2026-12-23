<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import AuthCard from '$lib/components/AuthCard.svelte';
	import { getLocalization } from '$lib/i18n';
	import { navbarVisible } from '$lib/stores.svelte.ts';

	navbarVisible.visible = true;

	const { t } = getLocalization();

	let isSubmitting = $state(false);

	const submit = async (e: Event) => {
		e.preventDefault();
		isSubmitting = true;
		const res = await fetch('/api/v1/users/forgot-password', {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify({
				email: email
			})
		});
		if (res.status === 200) {
			alert('Email was sent! Please check your inbox.');
			return;
		} else if (res.status === 404) {
			alert('user not found!');
		}
		isSubmitting = false;
	};

	let email = $state('');
</script>

<svelte:head>
	<title>ClassQuiz - Reset your Password</title>
</svelte:head>


{#snippet footer()}
	<a href="/account/login" class="link">{$t('design.back_login')}</a>
{/snippet}

<AuthCard title={$t('password_reset_page.reset_password')} subtitle={$t('design.reset_hint')} {footer}>
	<form onsubmit={submit} class="flex flex-col gap-5">
		<div>
			<label for="email" class="label">{$t('words.email')}</label>
			<input id="email" bind:value={email} name="email" type="email" class="input" autocomplete="email" />
		</div>
		<button class="btn btn-primary btn-lg w-full" disabled={email === '' || isSubmitting} type="submit">
			{$t('words.submit')}
		</button>
	</form>
</AuthCard>
