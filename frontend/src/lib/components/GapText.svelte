<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { Snippet } from 'svelte';
	import RichText from './RichText.svelte';

	interface Props {
		parts: string[];
		is_code?: boolean;
		/** Inhalt der Lücke, sonst ein leerer Strich */
		gap?: Snippet<[number]>;
		class?: string;
	}

	let { parts, is_code = false, gap, class: css = '' }: Props = $props();
</script>

<!-- Alles in einer Zeile, weil Zeilenumbrüche des Textes sichtbar sind -->
<!-- prettier-ignore -->
<div class="gap-text {css}" class:gap-code={is_code}>{#each parts as part, i}{#if is_code}{part}{:else}<RichText text={part} plain />{/if}{#if i < parts.length - 1}{#if gap}{@render gap(i)}{:else}<span class="blank"><span class="sr-only">…</span></span>{/if}{/if}{/each}</div>

<style>
	.gap-text {
		white-space: pre-wrap;
		overflow-wrap: anywhere;
		line-height: 1.9;
	}
	.gap-code {
		font-family: var(--font-code);
	}
	.blank {
		display: inline-block;
		min-width: 6em;
		border-bottom: 2px solid currentColor;
	}
</style>
