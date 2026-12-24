<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();
	let {
		session_data,
		selected_method = $bindable(),
		done = $bindable(),
		step = $bindable()
	} = $props();

	let backup_code = $state('');
	let isSubmitting = $state(false);

	let backup_code_valid = $derived(backup_code.length === 64);

	const continue_in_login = async (e: Event) => {
		e.preventDefault();
		if (!backup_code_valid) {
			return;
		}
		isSubmitting = true;
		const res = await fetch(`/api/v1/login/step/1?session_id=${session_data.session_id}`, {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify({ auth_type: 'BACKUP', data: backup_code })
		});
		if (res.status === 200) {
			window.location.reload();
			done = true;
		} else if (res.status === 403) {
			alert($t('design.account_locked'));
		} else if (res.status === 429) {
			alert($t('design.too_many'));
		} else if (res.status === 401) {
			alert($t('design.backup_wrong'));
		} else {
			step += 1;
			selected_method = null;
		}
	};
</script>

<form onsubmit={continue_in_login} class="flex flex-col gap-5">
	<div>
		<label for="backup_code" class="label">{$t('words.backup_code')}</label>
		<!-- svelte-ignore a11y_autofocus -->
		<input
			id="backup_code"
			bind:value={backup_code}
			name="backup_code"
			type="text"
			class="input"
			autocomplete="off"
			autofocus
		/>
	</div>
	<button class="btn btn-primary btn-lg w-full" disabled={!backup_code_valid || isSubmitting} type="submit">
		{$t('words.continue')}
	</button>
	
</form>
