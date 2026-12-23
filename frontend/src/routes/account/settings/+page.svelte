<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import Spinner from '$lib/Spinner.svelte';
	import SettingsShell from '$lib/components/SettingsShell.svelte';
	import { onMount } from 'svelte';
	const { t } = getLocalization();

	let user = $state(null);

	onMount(async () => {
		const res = await fetch('/api/v1/users/me');
		if (res.status !== 200) {
			window.location.assign('/account/login?returnTo=/account/settings');
			return;
		}
		user = await res.json();
	});
</script>

<svelte:head>
	<title>ClassQuiz - {$t('design.set_profile')}</title>
</svelte:head>

<SettingsShell>
	{#if !user}
		<Spinner />
	{:else}
		<section class="card flex flex-wrap items-center gap-x-6 gap-y-5 sm:p-7">
			<img
				class="bg-surface-2 h-28 w-28 rounded-2xl object-cover"
				src="/api/v1/users/avatar"
				alt="Avatar"
			/>
			<div class="min-w-0 flex-1 basis-60">
				<h1 class="section-title truncate">{user.username}</h1>
				<p class="text-secondary truncate">{user.email}</p>
				<div class="mt-4 flex flex-wrap gap-2.5">
					<a href="/account/settings/avatar" class="btn btn-primary">{$t('settings_page.change_avatar')}</a>
					<a href="/user/{user.id}" class="btn btn-secondary">{$t('design.public_profile')}</a>
				</div>
			</div>
		</section>
	{/if}
</SettingsShell>
