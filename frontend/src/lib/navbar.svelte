<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import { signedIn, pathname } from '$lib/stores';
	import { page } from '$app/state';
	import { beforeNavigate } from '$app/navigation';
	import { slide } from 'svelte/transition';
	import Logo from '$lib/components/Logo.svelte';

	const { t } = getLocalization();
	let menu_open = $state(false);
	beforeNavigate(() => {
		menu_open = false;
	});

	let search_query = $state('');
	const do_search = (e: Event) => {
		e.preventDefault();
		if (search_query.trim().length >= 1) {
			window.location.href = `/search?q=${encodeURIComponent(search_query.trim())}`;
		}
	};

	let links = $derived([
		...($signedIn
			? [
					{ href: '/dashboard', label: $t('words.dashboard') },
					{ href: '/results', label: $t('words.results') }
				]
			: []),
		{ href: '/explore', label: $t('words.explore') },
		{ href: '/play', label: $t('words.play') }
	]);
	const is_active = (href: string) => page.url.pathname.startsWith(href);
</script>

{#snippet search_field(id: string)}
	<form onsubmit={do_search} class="relative w-full" role="search">
		<label for={id} class="sr-only">{$t('words.search')}</label>
		<svg
			class="text-muted pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2"
			fill="none"
			stroke="currentColor"
			stroke-width="2.5"
			stroke-linecap="round"
			viewBox="0 0 24 24"
			aria-hidden="true"
		>
			<path d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
		</svg>
		<input
			{id}
			bind:value={search_query}
			type="search"
			placeholder={$t('words.search')}
			class="input min-h-11 pl-10"
		/>
	</form>
{/snippet}

{#snippet nav_links()}
	{#each links as link}
		<a
			href={link.href}
			aria-current={is_active(link.href) ? 'page' : undefined}
			class="hover:bg-surface-2 rounded-xl px-3.5 py-2.5 font-semibold transition {is_active(
				link.href
			)
				? 'bg-surface-2 text-primary'
				: 'text-secondary'}">{link.label}</a
		>
	{/each}
{/snippet}

{#snippet account_links()}
	{#if $signedIn}
		<a
			href="/account/settings"
			class="text-secondary hover:bg-surface-2 rounded-xl px-3.5 py-2.5 font-semibold transition"
			>{$t('words.settings')}</a
		>
		<a
			href="/api/v1/users/logout"
			class="text-secondary hover:bg-surface-2 rounded-xl px-3.5 py-2.5 font-semibold transition"
			>{$t('words.logout')}</a
		>
	{:else}
		{#if !import.meta.env.VITE_REGISTRATION_DISABLED}
			<a
				href="/account/register"
				class="text-secondary hover:bg-surface-2 rounded-xl px-3.5 py-2.5 font-semibold transition"
				>{$t('words.register')}</a
			>
		{/if}
		<a href="/account/login?returnTo={$pathname}" class="btn btn-ink">{$t('words.login')}</a>
	{/if}
{/snippet}

<header class="print:hidden bg-surface border-base sticky top-0 z-40 border-b">
	<div class="mx-auto flex max-w-[76rem] items-center gap-5 px-4 py-2.5 sm:px-8">
		<a href="/" class="shrink-0"><Logo /></a>

		<nav class="hidden items-center gap-1 lg:flex" aria-label={$t('design.main_menu')}>
			{@render nav_links()}
		</nav>
		<div class="hidden max-w-xs flex-1 lg:ml-auto lg:block">{@render search_field('nav_search')}</div>
		<div class="hidden shrink-0 items-center gap-1 lg:flex">{@render account_links()}</div>

		<button
			type="button"
			onclick={() => (menu_open = !menu_open)}
			aria-expanded={menu_open}
			aria-label={$t('design.menu')}
			class="icon-btn ml-auto lg:hidden"
		>
			<svg
				class="h-6 w-6"
				viewBox="0 0 24 24"
				fill="none"
				stroke="currentColor"
				stroke-width="2.2"
				stroke-linecap="round"
				aria-hidden="true"
			>
				{#if menu_open}<path d="M18 6 6 18M6 6l12 12" />{:else}<path d="M3 6h18M3 12h18M3 18h18" />{/if}
			</svg>
		</button>
	</div>

	{#if menu_open}
		<nav
			class="border-base flex flex-col gap-1 border-t px-4 py-3 lg:hidden"
			aria-label={$t('design.main_menu')}
			transition:slide|global={{ duration: 180 }}
		>
			<div class="pb-2">{@render search_field('nav_search_mobile')}</div>
			{@render nav_links()}
			{@render account_links()}
		</nav>
	{/if}
</header>
