<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { Markdown } from '$lib/quiztivity/types';
	import { marked } from 'marked';
	import { browser } from '$app/environment';

	interface Props {
		data: Markdown | undefined;
	}

	let { data = $bindable() }: Props = $props();

	if (!data) {
		data = {
			markdown: ''
		};
	}

	let rendered_html = $derived(browser ? marked.parse(data.markdown) : '');
</script>

<div class="grid gap-5 lg:grid-cols-2">
	<textarea
		class="input min-h-[60vh] p-4 font-mono"
		bind:value={data.markdown}
		aria-label="Markdown"
		placeholder="Markdown"
	></textarea>
	<div class="card docs-prose prose dark:prose-invert max-w-none">
		{@html rendered_html}
	</div>
</div>
