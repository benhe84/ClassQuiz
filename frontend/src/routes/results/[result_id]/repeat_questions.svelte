<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import RichText from '$lib/components/RichText.svelte';
	import { getLocalization } from '$lib/i18n';
	import type { Question } from '$lib/quiz_types';
	import type { QuestionStat } from './stats';

	interface Props {
		result_id: string;
		title: string;
		questions: Question[];
		stats: QuestionStat[];
	}
	let { result_id, title, questions, stats }: Props = $props();
	const { t } = getLocalization();

	// Schwer heißt: Höchstens die Hälfte der Antworten war richtig
	const hard = stats.flatMap((s, i) => (s.percent !== null && s.percent <= 50 ? [i] : []));
	const candidates = stats.flatMap((s, i) => (s.percent !== null ? [i] : []));
	let selected: number[] = $state(hard);
	let open = $state(false);
	let busy = $state(false);
	let error = $state('');

	const create = async () => {
		busy = true;
		error = '';
		const res = await fetch(`/api/v1/results/${result_id}/quiz`, {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ title: `${title} (${$t('design.repeat_suffix')})`, questions: selected })
		}).catch(() => undefined);
		if (res?.ok) {
			window.location.assign(`/edit?quiz_id=${(await res.json()).id}`);
			return;
		}
		error = res?.status === 409 ? 'design.storage_full' : 'design.save_error';
		busy = false;
	};
</script>

{#if candidates.length > 0}
	<section class="card flex flex-col gap-4">
		<div class="flex flex-wrap items-center justify-between gap-4">
			<div class="min-w-0 flex-1 basis-72">
				<h2 class="section-title">{$t('design.repeat_title')}</h2>
				<p class="text-secondary mt-1">
					{hard.length > 0 ? $t('design.repeat_hint') : $t('design.repeat_none')}
				</p>
			</div>
			<button
				type="button"
				class="btn btn-secondary"
				aria-expanded={open}
				onclick={() => (open = !open)}>{$t('design.repeat_choose')}</button
			>
			{#if !open && hard.length > 0}
				<button type="button" class="btn btn-primary" disabled={busy} onclick={create}
					>{$t('design.repeat_create', { n: selected.length })}</button
				>
			{/if}
		</div>
		{#if open}
			<ul class="divide-line divide-y">
				{#each candidates as i}
					<li>
						<label class="flex min-h-12 cursor-pointer items-center gap-3 py-2">
							<input type="checkbox" class="h-5 w-5 shrink-0" value={i} bind:group={selected} />
							<span class="min-w-0 flex-1 [overflow-wrap:anywhere]"
								>{i + 1}. <RichText text={questions[i].question} /></span
							>
							<strong class="tabular-nums">{stats[i].percent} %</strong>
						</label>
					</li>
				{/each}
			</ul>
			<button
				type="button"
				class="btn btn-primary self-start"
				disabled={busy || selected.length === 0}
				onclick={create}>{$t('design.repeat_create', { n: selected.length })}</button
			>
		{/if}
		{#if error}<p class="text-danger font-semibold" role="alert">{$t(error)}</p>{/if}
	</section>
{/if}
