<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { onMount } from 'svelte';
	import { getLocalization } from '$lib/i18n';

	interface Props {
		code: string | null | undefined;
		/** Am Beamer lässt sich nichts verschieben: Die Schrift richtet sich nach der längsten Zeile */
		big?: boolean;
		class?: string;
	}

	let { code, big = false, class: css = '' }: Props = $props();
	const { t } = getLocalization();

	let highlight: ((code: string) => string) | undefined = $state();
	let html = $derived(code && highlight ? highlight(code) : undefined);
	let longest = $derived(Math.max(20, ...(code ?? '').split('\n').map((line) => line.length)));

	onMount(async () => {
		const [core, python] = await Promise.all([
			import('highlight.js/lib/core'),
			import('highlight.js/lib/languages/python')
		]);
		core.default.registerLanguage('python', python.default);
		highlight = (text) => core.default.highlight(text, { language: 'python' }).value;
	});
</script>

{#if code}
	<!-- svelte-ignore a11y_no_noninteractive_tabindex -->
	<pre
		class="code-block {css}"
		tabindex="0"
		role="region"
		aria-label={$t('design.code')}
		style={big
			? `font-size: min(calc(var(--fit, 1) * clamp(1.125rem, 2.1vw, 2.5rem)), calc(86vw / ${longest * 0.62}))`
			: ''}><code>{#if html}{@html html}{:else}{code}{/if}</code></pre>
{/if}
