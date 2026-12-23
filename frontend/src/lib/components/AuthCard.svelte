<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import AnswerShape from '$lib/components/AnswerShape.svelte';

	interface Props {
		title: string;
		subtitle?: string;
		children?: import('svelte').Snippet;
		footer?: import('svelte').Snippet;
	}
	let { title, subtitle = '', children, footer }: Props = $props();
</script>

<div class="flex flex-1 items-center justify-center px-4 py-12">
	<div class="w-full max-w-md">
		<div class="mb-5 flex gap-2" aria-hidden="true">
			{#each ['a', 'b', 'c', 'd'] as letter, i}
				<span style="color: var(--answer-{letter})"><AnswerShape index={i} class="h-7 w-7" /></span>
			{/each}
		</div>
		<h1 class="page-title">{title}</h1>
		{#if subtitle}<p class="text-secondary mt-2 text-lg">{subtitle}</p>{/if}
		<div class="card mt-6 sm:p-7">
			{@render children?.()}
		</div>
		{#if footer}<p class="text-secondary mt-5">{@render footer()}</p>{/if}
	</div>
</div>
