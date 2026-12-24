<!--
SPDX-FileCopyrightText: 2026 benhe84
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { onMount, tick } from 'svelte';
	import { page } from '$app/state';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();

	let { children }: { children?: import('svelte').Snippet } = $props();

	let is_admin = $state(false);
	let links = $derived([
		{ href: '/account/settings', label: $t('design.set_profile') },
		{ href: '/account/settings/security', label: $t('design.set_security') },
		{ href: '/account/settings/devices', label: $t('design.sessions') },
		{ href: '/account/controllers', label: 'Controller' },
		{ href: '/account/settings/api-keys', label: $t('design.api_keys') },
		...(is_admin ? [{ href: '/account/settings/accounts', label: $t('design.accounts') }] : [])
	]);
	// Am Handy ist die Leiste breiter als der Bildschirm
	let nav: HTMLElement;
	onMount(async () => {
		const res = await fetch('/api/v1/admin/status').catch(() => undefined);
		if (res?.ok) is_admin = (await res.json()).admin;
		await tick();
		const active = nav.querySelector<HTMLElement>('[aria-current]');
		if (active) nav.scrollLeft = active.offsetLeft - 16;
	});
	const is_active = (href: string) =>
		href === '/account/settings' ? page.url.pathname === href : page.url.pathname.startsWith(href);
</script>

<div class="page flex flex-col gap-6">
	<p class="page-title font-display leading-tight tracking-tight">{$t('words.settings')}</p>
	<div class="grid items-start gap-x-10 gap-y-6 lg:grid-cols-[16rem_1fr]">
		<nav
			bind:this={nav}
			class="relative -mx-4 flex gap-1 overflow-x-auto px-4 pb-1 sm:-mx-8 sm:px-8 lg:sticky lg:top-24 lg:mx-0 lg:flex-col lg:overflow-visible lg:p-0"
			aria-label={$t('words.settings')}
		>
			{#each links as link}
				<a
					href={link.href}
					aria-current={is_active(link.href) ? 'page' : undefined}
					class="flex min-h-12 shrink-0 items-center rounded-xl px-4 font-semibold transition {is_active(
						link.href
					)
						? 'bg-surface-2 text-primary'
						: 'text-secondary hover:bg-surface-2'}">{link.label}</a
				>
			{/each}
		</nav>
		<div class="flex min-w-0 flex-col gap-6">{@render children?.()}</div>
	</div>
</div>
