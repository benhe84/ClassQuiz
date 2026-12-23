<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	// Schriften liegen lokal im Projekt, es gibt keinen Abruf bei Drittanbietern
	import '@fontsource-variable/bricolage-grotesque/index.css';
	import '@fontsource-variable/figtree/index.css';
	import '../app.css';
	import Navbar from '$lib/navbar.svelte';
	import Footer from '$lib/footer.svelte';
	import { pathname, signedIn } from '$lib/stores';
	import { page } from '$app/state';
	import { navbarVisible } from '$lib/stores.svelte';
	import { footerVisible } from '$lib/stores.svelte';
	import { initLocalizationContext } from '$lib/i18n';
	import { browser } from '$app/environment';
	import CommandPalette from '$lib/components/commandpalette.svelte';
	import BottomNav from '$lib/components/BottomNav.svelte';
	import ThemeToggle from '$lib/components/ThemeToggle.svelte';

	interface Props { children?: import('svelte').Snippet; }
	let { children }: Props = $props();

	// Beim Spielen eines Quiztivity sitzt unten schon dessen eigene Leiste
	let bottom_nav = $derived(
		navbarVisible.visible && $signedIn && !page.url.pathname.startsWith('/quiztivity/play')
	);

	const plausible_data_url = import.meta.env.VITE_PLAUSIBLE_DATA_URL;

	if (browser) {
		pathname.set(window.location.pathname);
	}

	let start_language = 'de';
	if (browser) { start_language = localStorage.getItem('language') ?? 'de'; }
	initLocalizationContext(start_language);
</script>

<div class="flex min-h-screen flex-col" class:max-sm:pb-16={bottom_nav}>
	{#if navbarVisible.visible}
		<Navbar />
	{/if}

	<main class="flex flex-1 flex-col">
		{@render children?.()}
	</main>
	{#if footerVisible.visible}
		<Footer />
	{/if}
	{#if bottom_nav}
		<BottomNav />
	{/if}
	{#if navbarVisible.visible}
		<ThemeToggle raised={bottom_nav} />
	{/if}
</div>

<CommandPalette />
