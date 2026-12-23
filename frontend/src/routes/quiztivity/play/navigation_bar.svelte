<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';

	interface Props {
		current_slide_index: number;
		question_count: number;
	}

	let { current_slide_index = $bindable(), question_count }: Props = $props();

	const { t } = getLocalization();
</script>

<div class="bg-surface border-base sticky bottom-0 border-t">
	<div class="mx-auto flex max-w-5xl items-center justify-between gap-4 px-4 py-3 pr-20 sm:px-8">
		<button class="btn btn-secondary" disabled={current_slide_index < 1} onclick={() => (current_slide_index -= 1)}>
			{$t('words.back')}
		</button>
		<span class="font-bold">{current_slide_index + 1} / {question_count}</span>
		<button
			class="btn btn-primary"
			disabled={current_slide_index >= question_count - 1}
			onclick={() => (current_slide_index += 1)}>{$t('words.next')}</button
		>
	</div>
</div>
