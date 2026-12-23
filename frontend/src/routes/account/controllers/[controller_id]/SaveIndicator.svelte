<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import { SaveStatus } from './commons';

	const { t } = getLocalization();

	interface Props {
		status: SaveStatus;
	}

	let { status }: Props = $props();
</script>

<p class="text-secondary min-h-6" role="status">
	{#if status === SaveStatus.Saved}
		<span class="text-success font-semibold">✓ {$t('design.saved')}</span>
	{:else if status === SaveStatus.Saving}
		{$t('design.saving')}
	{:else if status === SaveStatus.Error}
		<span class="text-danger font-semibold">{$t('design.save_error')}</span>
	{/if}
</p>
