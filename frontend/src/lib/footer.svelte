<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import LanguageToggle from './language-toggle.svelte';
	import { getLocalization } from '$lib/i18n';
	const { t } = getLocalization();
</script>

<footer class="print:hidden border-base mt-auto w-full border-t">
	<div
		class="text-secondary mx-auto flex max-w-[76rem] flex-col items-start gap-4 px-4 py-6 pr-20 text-[0.9375rem] sm:px-8 sm:pr-20 lg:flex-row lg:items-center lg:justify-between"
	>
		<div class="flex flex-col gap-x-6 gap-y-1 xl:flex-row">
			<p>
				{@html $t('footer.self_ads', {
					mawoka_link:
						'<a href="https://mawoka.eu" target="_blank" rel="noopener" class="link">Mawoka</a>',
					others_link: `<a href="/docs/attribution" class="link">${$t('words.other', { count: 2 })}</a>`,
					interpolation: { escapeValue: false }
				})}
			</p>
			<p>
				Designupdate
				<a href="https://github.com/benhe84" target="_blank" rel="noopener" class="link">benhe84</a>
			</p>
		</div>
		<div class="flex flex-wrap items-center gap-x-5 gap-y-2 lg:shrink-0 lg:flex-nowrap">
			<a href="/docs" class="link">{$t('words.docs')}</a>
			<a href="/docs/privacy-policy" class="link">{$t('design.privacy_short')}</a>
			<LanguageToggle />
		</div>
	</div>
</footer>
