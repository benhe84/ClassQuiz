<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import { DateTime } from 'luxon';
	import { UAParser } from 'ua-parser-js';
	import Spinner from '$lib/Spinner.svelte';
	import SettingsShell from '$lib/components/SettingsShell.svelte';
	import { onMount } from 'svelte';
	const { t } = getLocalization();

	let sessions = $state([]);
	let this_session = $state(null);
	let loading = $state(true);

	const formatDate = (date: string) => DateTime.fromISO(date).toLocaleString(DateTime.DATETIME_MED);

	const getFormattedUserAgent = (userAgent: string) => {
		const r = new UAParser(userAgent).getResult();
		return `${r.browser.name ?? $t('words.unknown')} ${r.browser.version ?? ''} (${r.os.name ?? $t('words.unknown')})`;
	};

	onMount(async () => {
		const [sessionsRes, sessionRes] = await Promise.all([
			fetch('/api/v1/users/sessions/list'),
			fetch('/api/v1/users/session')
		]);
		if (sessionsRes.status === 200) sessions = await sessionsRes.json();
		if (sessionRes.status === 200) this_session = await sessionRes.json();
		loading = false;
	});

	const deleteSession = async (session_id: string) => {
		const res = await fetch(`/api/v1/users/sessions/${session_id}`, { method: 'DELETE' });
		if (res.status === 200) window.location.reload();
	};
</script>

<svelte:head>
	<title>ClassQuiz - {$t('design.sessions')}</title>
</svelte:head>

<SettingsShell>
	<h1 class="section-title">{$t('design.sessions')}</h1>
	{#if loading}
		<Spinner />
	{:else}
		<ul class="card divide-line divide-y p-0">
			{#each sessions as session}
				<li class="flex flex-wrap items-center gap-x-4 gap-y-2 px-5 py-4">
					<div class="min-w-0 flex-1 basis-64">
						<p class="font-bold">{getFormattedUserAgent(session.user_agent)}</p>
						<p class="text-secondary text-[0.9375rem]">
							{$t('design.last_seen')}: {formatDate(session.last_seen)}
						</p>
					</div>
					{#if session.id === this_session?.id}
						<span class="text-success font-bold">{$t('design.this_device')}</span>
					{:else}
						<button onclick={() => deleteSession(session.id)} class="btn btn-danger">
							{$t('words.logout')}
						</button>
					{/if}
				</li>
			{/each}
		</ul>
	{/if}
</SettingsShell>
