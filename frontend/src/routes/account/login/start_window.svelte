<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import OAuthBlock from './oauth_block.svelte';

	let { session_data = $bindable({}), step = $bindable() } = $props();

	const { t } = getLocalization();
	let email = $state('');
	let emailEmpty = $derived(email === '');
	let isSubmitting = $state(false);

	const start_login = async (e: Event): Promise<void> => {
		e.preventDefault();
		if (emailEmpty) {
			return;
		}
		isSubmitting = true;

		const res = await fetch('/api/v1/login/start', {
			method: 'post',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify({ email: email })
		});
		session_data = await res.json();
		step = 1;
	};
</script>

<form onsubmit={start_login} class="flex flex-col gap-5">
	<div>
		<label for="email" class="label">{$t('login_page.email_or_username')}</label>
		<input
			id="email"
			bind:value={email}
			name="email"
			type="text"
			class="input"
			autocomplete="username"
		/>
	</div>
	<button class="btn btn-primary btn-lg w-full" disabled={emailEmpty || isSubmitting} type="submit">
		{$t('words.continue')}
	</button>
	<a href="/account/reset-password" class="link self-start">{$t('register_page.forgot_password?')}</a>
</form>
<OAuthBlock />
