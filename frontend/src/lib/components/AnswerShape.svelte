<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { answer_shapes } from '$lib/answer_style';

	interface Props {
		index: number;
		class?: string;
	}
	let { index, class: css = 'h-6 w-6' }: Props = $props();
	let shape = $derived(answer_shapes[index % answer_shapes.length]);
</script>

<svg class="shrink-0 {css}" viewBox="0 0 24 24" role="img" aria-label={shape.name}>
	<path d={shape.path} fill="currentColor" />
</svg>
