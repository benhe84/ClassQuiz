<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import MediaComponent from '$lib/editor/MediaComponent.svelte';
	import { answer_shapes } from '$lib/answer_style';

	interface Props {
		id: string;
		cover_image?: string | null;
		class?: string;
	}
	let { id, cover_image = null, class: css = 'h-24' }: Props = $props();

	// Ohne Titelbild bekommt jedes Quiz dauerhaft dieselbe Farbe und Form
	const variants = [
		['#4F46E5', '#7A72F5'],
		['#FFB020', '#FFC95E'],
		['#0F766E', '#23958B'],
		['#FF7A8A', '#FF9FAB']
	];
	let hash = $derived([...String(id)].reduce((sum, c) => (sum * 31 + c.charCodeAt(0)) >>> 0, 7));
	let colors = $derived(variants[hash % 4]);
	let shape = $derived(answer_shapes[(hash >>> 3) % 4]);
</script>

<div class="relative overflow-hidden {css}" style="background-color: {colors[0]}">
	{#if cover_image}
		<MediaComponent src={cover_image} css_classes="absolute inset-0 h-full w-full object-cover" />
	{:else}
		<svg
			class="absolute -top-9 -right-7 h-48 w-48"
			viewBox="0 0 24 24"
			fill={colors[1]}
			aria-hidden="true"><path d={shape.path} /></svg
		>
	{/if}
</div>
