<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import type { PageData } from './$types';
	import SettingsShell from '$lib/components/SettingsShell.svelte';
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();
	interface Props { data: PageData; }
	let { data }: Props = $props();
	const controllers = data.controllers;
</script>

<svelte:head>
	<title>ClassQuiz - Controller</title>
</svelte:head>

<SettingsShell>
	<div class="flex flex-wrap items-center justify-between gap-4">
		<h1 class="section-title">ClassQuiz-Controller</h1>
		{#if controllers.length !== 0}
			<a href="/account/controllers/add" class="btn btn-primary">{$t('controllers.add_new_controller')}</a>
		{/if}
	</div>

	{#if controllers.length === 0}
		<div class="card empty">
			<p>{$t('design.no_controllers')}</p>
			<a href="/account/controllers/add" class="btn btn-primary">{$t('controllers.add_new_controller')}</a>
		</div>
	{:else}
		<div class="table-wrap">
			<table class="table">
				<thead>
					<tr>
						<th>{$t('words.name')}</th>
						<th>{$t('controllers.player_name')}</th>
						<th>{$t('controllers.first_seen')}</th>
						<th>{$t('controllers.last_seen')}</th>
						<th>{$t('words.version')}</th>
					</tr>
				</thead>
				<tbody>
					{#each controllers as controller}
						<tr>
							<td><a href="/account/controllers/{controller.id}" class="link">{controller.name}</a></td>
							<td>{controller.player_name}</td>
							<td>{controller.first_seen ? new Date(controller.first_seen).toLocaleString() : $t('words.never')}</td>
							<td>{controller.last_seen ? new Date(controller.last_seen).toLocaleString() : $t('words.never')}</td>
							<td>{controller.os_version ?? $t('words.unknown')}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
	{/if}
</SettingsShell>
