<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	interface Props {
		size?: number;
		wordmark?: boolean;
	}
	let { size = 28, wordmark = true }: Props = $props();
</script>

<span class="inline-flex items-center gap-2.5">
	<svg width={size} height={size} viewBox="0 0 30 30" aria-hidden="true">
		<circle cx="7" cy="7" r="6" fill="var(--answer-a)" />
		<path d="M23 1l6.5 12h-13z" fill="var(--answer-b)" />
		<rect x="1" y="17" width="12" height="12" rx="2" fill="var(--answer-c)" />
		<path d="M20 17h6v3.5h3.5v5H26V29h-6v-3.5h-3.5v-5H20z" fill="var(--answer-d)" />
	</svg>
	{#if wordmark}
		<span class="font-display text-xl font-extrabold tracking-tight">ClassQuiz</span>
	{:else}
		<span class="sr-only">ClassQuiz</span>
	{/if}
</span>
