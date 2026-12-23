<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { QuizTivityTypes } from './types';
	import { getLocalization } from '$lib/i18n';
	import { fade } from 'svelte/transition';

	const { t } = getLocalization();
	interface Props {
		type: QuizTivityTypes | undefined;
	}

	let { type = $bindable() }: Props = $props();

	const PageTypes = [
		/*		{
			name: 'Pdf',
			description: 'Upload a PDF!',
			type: QuizTivityTypes.PDF,
			svg: undefined
		},*/
		{
			name: 'Memory',
			description: 'Matching Pairs game',
			type: QuizTivityTypes.MEMORY,
			svg: undefined
		},
		{
			name: 'Markdown',
			description: 'Add content in Markdown format!',
			type: QuizTivityTypes.MARKDOWN,
			svg: undefined
		},
		{
			name: 'Multiple Choice',
			description: 'Multiple Choice Quiz',
			type: QuizTivityTypes.ABCD,
			svg: undefined
		}
	];
</script>

<div class="modal-backdrop" transition:fade|global={{ duration: 100 }}>
	<div class="modal flex flex-col gap-5" role="dialog" aria-modal="true">
		<h1 class="text-2xl font-bold">{$t('quiztivity.editor.select_page_type')}</h1>
		<div class="grid gap-3">
			{#each PageTypes as pt}
				<button
					type="button"
					class="border-base hover:bg-surface-2 rounded-2xl border-2 p-4 text-left transition"
					onclick={() => {
						type = pt.type;
					}}
				>
					<span class="block text-lg font-bold">{pt.name}</span>
					<span class="text-secondary block text-[0.9375rem]">{pt.description}</span>
				</button>
			{/each}
		</div>
		<button type="button" class="btn btn-secondary self-end" onclick={() => (type = undefined)}>
			{$t('words.close')}
		</button>
	</div>
</div>
