<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import type { QuizData } from '$lib/quiz_types';
	import QuizCover from '$lib/components/QuizCover.svelte';

	interface Props {
		data: QuizData & { id: string };
		start: () => void;
	}
	let { data, start }: Props = $props();

	const { t } = getLocalization();
</script>

<div class="card my-auto overflow-hidden p-0">
	<QuizCover id={data.id} cover_image={data.cover_image} class="h-44 sm:h-56" />
	<div class="flex flex-col items-start gap-5 p-6 sm:p-9">
		<div class="flex flex-col gap-2">
			<h1 class="page-title">{@html data.title}</h1>
			{#if data.description}<p class="text-secondary text-lg">{@html data.description}</p>{/if}
			<p class="text-muted">
				{data.questions.length}
				{$t('words.question', { count: data.questions.length })}
			</p>
		</div>
		<button class="btn btn-primary btn-lg" onclick={start}>{$t('design.practice_start')}</button>
	</div>
</div>
