<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import AuthCard from '$lib/components/AuthCard.svelte';
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();
	let { data } = $props();
	const { error } = data;
</script>

<AuthCard title={$t('design.oauth_fail')}>
	<div class="flex flex-col gap-5">
		<p>{error === 'email' ? $t('design.oauth_mail') : $t('design.oauth_other')}</p>
		<a href="/account/login" class="btn btn-primary btn-lg w-full">{$t('design.back_login')}</a>
	</div>
</AuthCard>
