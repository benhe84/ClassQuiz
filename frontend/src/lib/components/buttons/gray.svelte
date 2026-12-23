<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	interface Props {
		disabled?: boolean;
		flex?: boolean;
		href?: undefined | string;
		target?: undefined | string;
		children?: import('svelte').Snippet;
		onclick?: (event: MouseEvent) => void;
	}

	let {
		disabled = false,
		flex = false,
		href = undefined,
		target = '_self',
		children,
		onclick
	}: Props = $props();
</script>

{#if href}
	<a
		{href}
		{target}
		aria-disabled={disabled}
		class="btn btn-secondary w-full"
		class:pointer-events-none={disabled}
		{onclick}
	>
		{@render children?.()}
	</a>
{:else}
	<button {disabled} class="btn btn-secondary w-full" {onclick}>
		{@render children?.()}
	</button>
{/if}
