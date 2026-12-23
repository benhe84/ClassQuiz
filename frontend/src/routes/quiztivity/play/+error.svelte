<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { navbarVisible} from '$lib/stores.svelte.ts';
	import { page } from '$app/state';
	import { getLocalization } from '$lib/i18n';

	navbarVisible.visible = true;
	let status = page.status;
	const { t } = getLocalization();
</script>

<svelte:head>
	<title>{$t('words.error')} - {status}</title>
</svelte:head>
<div class="page page-narrow empty my-auto">
	<h1 class="font-display text-primary text-8xl font-extrabold">{status}</h1>
	<p class="max-w-md text-xl">
		{#if status === 404}
			{$t('error_page.404_text')}
		{:else if status === 410}
			{$t('quiztivity.share_expired')}
		{:else}
			{$t('error_page.unknown_error_text')}
		{/if}
	</p>
	<a href="/" class="btn btn-primary btn-lg">{$t('design.to_start')}</a>
</div>
