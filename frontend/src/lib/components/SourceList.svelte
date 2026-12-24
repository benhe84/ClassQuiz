<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { onMount } from 'svelte';
	import { getLocalization } from '$lib/i18n';
	import type { QuizSource } from '$lib/quiz_types';

	interface Props {
		quiz_id: string;
		class?: string;
	}
	let { quiz_id, class: css = '' }: Props = $props();
	const { t } = getLocalization();
	let sources: QuizSource[] = $state([]);

	onMount(async () => {
		const res = await fetch(`/api/v1/quiz/sources/${quiz_id}`).catch(() => undefined);
		if (res?.ok) sources = await res.json();
	});

	const place = (s: QuizSource) =>
		s.place === 'question'
			? `${$t('words.question')} ${(s.question ?? 0) + 1}`
			: $t(s.place === 'cover' ? 'design.cover' : 'editor.bg_image');
</script>

<!-- TULLU: Titel, Urheber, Lizenz, Link zur Lizenz und Ursprung -->
{#if sources.length > 0}
	<section class={css}>
		<h2 class="section-title">{$t('design.sources')}</h2>
		<ul class="mt-2 flex flex-col gap-1">
			{#each sources as entry}
				{@const s = entry.source}
				<li class="[overflow-wrap:anywhere]">
					{place(entry)}: {$t(`design.media_${s.media}`)}
					„<a href={s.title_url} target="_blank" rel="noopener" class="link">{s.title}</a>“
					{$t('design.source_by')}
					<a href={s.author_url} target="_blank" rel="noopener" class="link">{s.author}</a>
					{$t('design.source_license')}
					<a href={s.license_url} target="_blank" rel="noopener" class="link">{s.license}</a>
				</li>
			{/each}
		</ul>
	</section>
{/if}
