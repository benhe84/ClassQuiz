<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { onMount } from 'svelte';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();
	/** raised: am Handy über der unteren Menüleiste */
	let { raised = false }: { raised?: boolean } = $props();
	let dark = $state(false);

	onMount(() => {
		dark = document.documentElement.classList.contains('dark');
	});

	const toggle = () => {
		dark = !dark;
		localStorage.setItem('theme', dark ? 'dark' : 'light');
		document.documentElement.classList.toggle('dark', dark);
	};
</script>

<button
	type="button"
	onclick={toggle}
	aria-pressed={dark}
	aria-label={$t('index_page.dark_mode')}
	title={$t('index_page.dark_mode')}
	class="text-muted border-base bg-surface hover:bg-surface-2 fixed right-4 z-30 grid h-11 w-11 place-items-center rounded-full border transition print:hidden {raised ? 'bottom-20 sm:bottom-4' : 'bottom-4'}"
>
	<svg
		class="h-5 w-5"
		fill="none"
		stroke="currentColor"
		stroke-width="2"
		stroke-linecap="round"
		stroke-linejoin="round"
		viewBox="0 0 24 24"
		aria-hidden="true"
	>
		{#if dark}
			<path
				d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"
			/>
		{:else}
			<path
				d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"
			/>
		{/if}
	</svg>
</button>
