<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import RichText from '$lib/components/RichText.svelte';

	/** Das Feld, in dem zuletzt geschrieben wurde: die Frage oder eine Antwort */
	let { target }: { target?: HTMLElement } = $props();
	const { t } = getLocalization();

	const formulas = [
		{ name: 'design.f_fraction', code: '\\frac{a}{b}' },
		{ name: 'design.f_root', code: '\\sqrt{x}' },
		{ name: 'design.f_power', code: 'x^{2}' },
		{ name: 'design.f_index', code: 'v_{0}' },
		{ name: 'design.f_unit', code: '9{,}81\\,\\mathrm{\\frac{m}{s^2}}' },
		{ name: 'design.f_degree', code: '20\\,^\\circ\\mathrm{C}' },
		{ name: 'design.f_times', code: '3 \\cdot 10^{8}' },
		{ name: 'design.f_greek', code: '\\Delta \\alpha' }
	];

	const get_text_before_cursor = (field: HTMLElement): string => {
		if (field instanceof HTMLInputElement || field instanceof HTMLTextAreaElement)
			return field.value.slice(0, field.selectionStart ?? undefined);
		const selection = window.getSelection();
		if (!selection?.rangeCount) return '';
		const range = document.createRange();
		range.selectNodeContents(field);
		range.setEnd(selection.getRangeAt(0).endContainer, selection.getRangeAt(0).endOffset);
		return range.toString();
	};

	const insert = (source: string, sign: string) => {
		const field = target?.isConnected ? target : document.querySelector<HTMLElement>('.rich-text');
		if (!field) return;
		if (document.activeElement !== field) {
			field.focus();
			if (field.isContentEditable) window.getSelection()?.selectAllChildren(field);
			if (field.isContentEditable) window.getSelection()?.collapseToEnd();
		}
		// Steht der Cursor schon in einer Formel, braucht es keine weiteren Zeichen
		const inside = get_text_before_cursor(field).split(sign).length % 2 === 0;
		document.execCommand('insertText', false, inside ? source : `${sign}${source}${sign}`);
	};
</script>

<details class="group">
	<summary class="link inline-flex min-h-11 cursor-pointer items-center"
		>+ {$t('design.formula')}</summary
	>
	<p class="text-secondary mt-1 mb-3">{$t('design.formula_hint')}</p>
	<div class="flex flex-wrap gap-2">
		{#each formulas as formula}
			<button
				type="button"
				class="tool"
				title={$t(formula.name)}
				aria-label={$t(formula.name)}
				onmousedown={(e) => e.preventDefault()}
				onclick={() => insert(formula.code, '$')}
			>
				<RichText text="${formula.code}$" plain />
			</button>
		{/each}
		<button
			type="button"
			class="tool"
			title={$t('design.f_code')}
			onmousedown={(e) => e.preventDefault()}
			onclick={() => insert('print(x)', '`')}><RichText text="`print(x)`" plain /></button
		>
	</div>
</details>

<style>
	.tool {
		min-width: 3.25rem;
		min-height: 3rem;
		border: 1px solid var(--field);
		border-radius: 0.75rem;
		padding: 0.25rem 0.8rem;
	}
	.tool:hover {
		background-color: var(--surface-2);
	}
</style>
