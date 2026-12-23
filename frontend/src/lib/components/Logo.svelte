<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	interface Props {
		size?: number;
		wordmark?: boolean;
	}
	let { size = 32, wordmark = true }: Props = $props();
</script>

<span class="inline-flex items-center gap-2.5">
	<!-- Dasselbe Zeichen wie static/icon.svg: ein Q, dessen Strich ein Haken ist -->
	<svg width={size} height={size} viewBox="0 0 512 512" aria-hidden="true">
		<rect width="512" height="512" rx="116" fill="#4338ca" />
		<g fill="none" stroke-width="58" stroke-linecap="round" stroke-linejoin="round">
			<circle cx="212" cy="244" r="126" stroke="#fff" />
			<path d="M236 308L312 392L426 240" stroke="#4338ca" stroke-width="104" />
			<path d="M236 308L312 392L426 240" stroke="#ffb020" />
		</g>
	</svg>
	{#if wordmark}
		<span class="font-display text-xl font-extrabold tracking-tight">ClassQuiz</span>
	{:else}
		<span class="sr-only">ClassQuiz</span>
	{/if}
</span>
