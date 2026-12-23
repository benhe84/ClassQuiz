<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();
	let { backup_code = $bindable() } = $props();

	let already_downloaded = false;

	const download_code = (force = false) => {
		if (already_downloaded && !force) {
			return;
		}
		const el = document.createElement('a');
		el.setAttribute('href', `data:text/plain;charset=utf-8,${backup_code}`);
		el.setAttribute('download', 'ClassQuiz-Backup-Code.txt');
		el.style.display = 'none';
		document.body.appendChild(el);
		el.click();
		document.body.removeChild(el);
		already_downloaded = true;
	};
</script>

<div class="modal-backdrop">
	<div class="modal flex flex-col gap-5" role="dialog" aria-modal="true">
		<h2 class="section-title">{$t('security_settings.backup_codes.your_backup_code')}</h2>
		<p class="bg-surface-2 rounded-xl p-4 font-mono text-lg break-all select-all">{backup_code}</p>
		<p>{$t('security_settings.backup_codes.save_somewhere_save')}</p>
		<div class="flex flex-wrap justify-end gap-2.5">
			<button onclick={() => (backup_code = undefined)} class="btn btn-secondary">
				{$t('words.close')}
			</button>
			<button onclick={() => download_code(true)} class="btn btn-primary">
				{$t('security_settings.backup_codes.download_code')}
			</button>
		</div>
	</div>
</div>
