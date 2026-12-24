<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';

	interface Props {
		session_data: any;
		selected_method: any;
		done: any;
		step: any;
	}

	let {
		session_data,
		selected_method = $bindable(),
		done = $bindable(),
		step = $bindable()
	}: Props = $props();

	const { t } = getLocalization();
	let totp = $state('');

	let totp_valid = $derived(totp.length === 6);

	const continue_in_login = async (e: Event) => {
		e.preventDefault();
		if (!totp_valid) {
			return;
		}
		const res = await fetch(
			`/api/v1/login/step/${step}?session_id=${session_data.session_id}`,
			{
				method: 'POST',
				headers: {
					'Content-Type': 'application/json'
				},
				body: JSON.stringify({ auth_type: 'TOTP', data: totp })
			}
		);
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
				/*				alertModal.set({
					open: true,
					body: "This shouldn't happen. Please try again.",
					title: 'Unknown error'
				});*/
				alert($t('words.error'));
				window.location.reload();
			}
			if (data.detail === 'totp wrong') {
				/*				alertModal.set({
					open: true,
					body: 'Wrong Totp-Code. please try again.',
					title: 'Totp Error'
				});*/
				alert($t('design.code_wrong'));
				totp = '';
			}
		}
	};
</script>

<form onsubmit={continue_in_login} class="flex flex-col gap-5">
	<div>
		<label for="totp" class="label">{$t('words.totp')}</label>
		<!-- svelte-ignore a11y_autofocus -->
		<input
			id="totp"
			bind:value={totp}
			name="totp"
			type="text"
			class="input"
			autocomplete="one-time-code"
			autofocus
		/>
	</div>
	<button class="btn btn-primary btn-lg w-full" disabled={!totp_valid} type="submit">
		{$t('words.continue')}
	</button>
	<button type="button" onclick={() => (selected_method = 'BACKUP')} class="link self-start">
		{$t('login_page.use_backup_code')}
	</button>
</form>
