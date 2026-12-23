<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();
</script>

<svelte:head>
	<title>ClassQuiz - Controller</title>
</svelte:head>

<div class="page page-narrow empty my-auto">
	<h1 class="page-title">ClassQuiz-Controller</h1>
	<p class="max-w-md text-xl">{$t('design.controller_text')}</p>
	<p>{$t('design.controller_soon')}</p>
</div>
