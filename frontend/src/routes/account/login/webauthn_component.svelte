<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { startAuthentication } from '@simplewebauthn/browser';
	import { getLocalization } from '$lib/i18n';
	// import { alertModal } from '$lib/stores';

	const { t } = getLocalization();
	let {
		session_data,
		selected_method = $bindable(),
		done = $bindable(),
		step = $bindable()
	} = $props();

	let isLoading = $state(false);

	const start_thing = async () => {
		const data = JSON.parse(session_data.webauthn_data);
		let asseResp;
		isLoading = true;
		try {
			asseResp = await startAuthentication({ optionsJSON: data });
		} catch (e) {
			console.error(e);
			/*			alertModal.set({
				open: true,
				body: e,
				title: 'Unknown error'
			});*/
			alert($t('words.error'));
			isLoading = false;
		}
		const res = await fetch(
			`/api/v1/login/step/${step}?session_id=${session_data.session_id}`,
			{
				method: 'POST',
				headers: {
					'Content-Type': 'application/json'
				},
				body: JSON.stringify({ auth_type: 'PASSKEY', data: asseResp })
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
			if (data.detail === 'webauthn failed') {
				/*				alertModal.set({
					open: true,
					body: 'Webauthn failed. Please try again.',
					title: 'Webauthn Error'
				});*/
				alert('Webauthn failed');
			}
		}
		isLoading = false;
	};
</script>

<div class="flex flex-col gap-5">
	<p>{$t('design.passkey_hint')}</p>
	<button class="btn btn-primary btn-lg w-full" disabled={isLoading} onclick={start_thing}>
		{$t('words.start')}
	</button>
	<button type="button" onclick={() => (selected_method = 'BACKUP')} class="link self-start">
		{$t('login_page.use_backup_code')}
	</button>
</div>
