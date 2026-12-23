<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import type { PageData } from './$types';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();
</script>

<svelte:head>
	<title>ClassQuiz - {$t('words.results')}</title>
</svelte:head>

<div class="page flex flex-col gap-7">
	<h1 class="page-title">{$t('results_page.title')}</h1>
	{#if data.results.length === 0}
		<div class="card empty">
			<p class="text-lg">{$t('results_page.no_results_so_far')}</p>
			<a href="/dashboard" class="btn btn-primary">{$t('words.dashboard')}</a>
		</div>
	{:else}
		<div class="table-wrap">
			<table class="table">
				<thead>
					<tr>
						<th>{$t('results_page.quiz_title')}</th>
						<th>{$t('results_page.date_played')}</th>
						<th class="text-right">{$t('results_page.player_count')}</th>
						<th>{$t('words.note')}</th>
					</tr>
				</thead>
				<tbody>
					{#each data.results as result}
						<tr>
							<td class="min-w-56">
								<a href="/results/{result.id}" class="link">{@html result.title}</a>
							</td>
							<td class="whitespace-nowrap">
								{new Date(result.timestamp).toLocaleString([], {
									dateStyle: 'medium',
									timeStyle: 'short'
								})}
							</td>
							<td class="text-right tabular-nums">{Object.keys(result.player_scores).length}</td>
							<td>{result.note ?? ''}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
	{/if}
</div>
