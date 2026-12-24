<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';

	let {
		session_data,
		selected_method = $bindable(),
		done = $bindable(),
		step = $bindable()
	} = $props();

	const { t } = getLocalization();
	let password = $state();

	const continue_in_login = async (e: Event) => {
		e.preventDefault();
		if (!password) {
			return;
		}
		const res = await fetch(`/api/v1/login/step/1?session_id=${session_data.session_id}`, {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify({ auth_type: 'PASSWORD', data: password })
		});
		if (res.status === 200) {
			window.location.reload();
			done = true;
		} else if (res.status === 202) {
			step += 1;
			selected_method = null;
		} else if (res.status === 403) {
			alert($t('design.account_locked'));
		} else if (res.status === 429) {
			alert($t('design.too_many'));
		} else if (res.status === 401) {
			let data;
			try {
				data = await res.json();
			} catch {
				alert($t('words.error'));
				window.location.reload();
			}
			if (data.detail === 'wrong credentials') {
				/*				alertModal.set({
					open: true,
					body: 'Please try again. Your email and or password were incorrect.',
					title: 'Wrong Credentials'
				});*/
				alert($t('design.login_wrong'));
			}
		}
	};
</script>

<form onsubmit={continue_in_login} class="flex flex-col gap-5">
	<div>
		<label for="password" class="label">{$t('words.password')}</label>
		<!-- svelte-ignore a11y_autofocus -->
		<input
			id="password"
			bind:value={password}
			name="password"
			type="password"
			class="input"
			autocomplete="current-password"
			autofocus
		/>
	</div>
	<button class="btn btn-primary btn-lg w-full" disabled={!password} type="submit">
		{$t('words.continue')}
	</button>
	<button type="button" onclick={() => (selected_method = 'BACKUP')} class="link self-start">
		{$t('login_page.use_backup_code')}
	</button>
</form>
