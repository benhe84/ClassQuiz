<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import QRCode from 'qrcode';
	import Spinner from '$lib/Spinner.svelte';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();

	interface Props {
		totp_data: { url: string; secret: string } | undefined;
	}

	let { totp_data = $bindable() }: Props = $props();

	const get_image_url = async () => {
		return await QRCode.toDataURL(totp_data.url);
	};
</script>

<div class="modal-backdrop">
	<div class="modal flex flex-col gap-5" role="dialog" aria-modal="true">
		<h2 class="section-title">{$t('security_settings.totp_setup.totp_setup')}</h2>
		<p>{$t('security_settings.totp_setup.scan_to_set_up')}</p>
		{#await get_image_url()}
			<Spinner my_20={false} />
		{:then data}
			<img src={data} alt="QR-Code" class="mx-auto h-56 w-56 rounded-xl" />
		{/await}
		<p>{$t('security_settings.totp_setup.enter_as_secret_if_no_see_code')}</p>
		<p class="bg-surface-2 rounded-xl p-4 font-mono break-all select-all">{totp_data.secret}</p>
		<p class="font-bold">{$t('security_settings.totp_setup.do_not_forget_backup_code')}</p>
		<button onclick={() => (totp_data = undefined)} class="btn btn-primary self-end">
			{$t('words.close')}
		</button>
	</div>
</div>
