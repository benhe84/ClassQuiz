<!--
SPDX-FileCopyrightText: 2026 benhe84
SPDX-License-Identifier: MPL-2.0
-->
<script lang="ts">
	import { page } from '$app/state';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();

	let links = $derived([
		{ href: '/dashboard', label: 'Quiz', icon: 'M4 5h16M4 12h16M4 19h16' },
		{ href: '/results', label: $t('words.results'), icon: 'M5 20v-9M12 20V4M19 20v-6' },
		{
			href: '/explore',
			label: $t('words.explore'),
			icon: 'M21 21l-5-5M18 10.5a7.5 7.5 0 1 1-15 0a7.5 7.5 0 0 1 15 0z'
		},
		{
			href: '/account/settings',
			label: $t('design.account'),
			icon: 'M12 12a4 4 0 1 0 0-8a4 4 0 0 0 0 8zM4 21c0-4 4-6 8-6s8 2 8 6'
		}
	]);
	const is_active = (href: string) =>
		page.url.pathname.startsWith(href) ||
		(href === '/account/settings' && page.url.pathname.startsWith('/account'));
</script>

<nav
	class="bg-surface border-base fixed inset-x-0 bottom-0 z-40 grid grid-cols-4 border-t px-2 pt-1.5 pb-[max(0.375rem,env(safe-area-inset-bottom))] sm:hidden print:hidden"
	aria-label={$t('design.main_menu')}
>
	{#each links as link}
		<a
			href={link.href}
			aria-current={is_active(link.href) ? 'page' : undefined}
			class="flex min-h-13 flex-col items-center justify-center gap-0.5 rounded-xl text-sm font-semibold {is_active(
				link.href
			)
				? 'bg-surface-2 text-primary'
				: 'text-secondary'}"
		>
			<svg
				class="h-5.5 w-5.5"
				viewBox="0 0 24 24"
				fill="none"
				stroke="currentColor"
				stroke-width="2"
				stroke-linecap="round"
				stroke-linejoin="round"
				aria-hidden="true"><path d={link.icon} /></svg
			>
			{link.label}
		</a>
	{/each}
</nav>
