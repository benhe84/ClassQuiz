<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { has_formula, load_katex, render_markup } from '$lib/markup.svelte';

	interface Props {
		text: string | null | undefined;
		/** Antworten sind reiner Text, Fragen enthalten einfache Auszeichnungen als HTML */
		plain?: boolean;
	}

	let { text, plain = false }: Props = $props();
	let value = $derived(String(text ?? ''));

	$effect(() => {
		if (has_formula(value)) load_katex();
	});
</script>

{@html render_markup(value, plain)}
