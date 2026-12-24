<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import CodeBlock from '$lib/components/CodeBlock.svelte';

	let { code = $bindable() }: { code?: string | null } = $props();
	const { t } = getLocalization();

	let open = $state(Boolean(code));
	let field: HTMLTextAreaElement | undefined = $state();

	const insert = (text: string) => document.execCommand('insertText', false, text);

	const onkeydown = (e: KeyboardEvent) => {
		if (!field || e.isComposing) return;
		const { selectionStart: start, selectionEnd: end, value } = field;
		const line_start = value.lastIndexOf('\n', start - 1) + 1;
		const before = value.slice(line_start, start);
		if (e.key === 'Escape') {
			// Tab rückt ein, deshalb braucht es einen anderen Weg aus dem Feld
			field.blur();
		} else if (e.key === 'Tab' && !e.shiftKey) {
			e.preventDefault();
			insert(' '.repeat(4 - (before.length % 4)));
		} else if (e.key === 'Enter' && !e.ctrlKey && !e.metaKey) {
			e.preventDefault();
			const indent = before.match(/^ */)?.[0] ?? '';
			insert('\n' + indent + (before.trimEnd().endsWith(':') ? '    ' : ''));
		} else if (e.key === 'Backspace' && start === end && before && !before.trim()) {
			e.preventDefault();
			field.setSelectionRange(start - (((before.length - 1) % 4) + 1), end);
			document.execCommand('delete');
		}
	};

	const show = () => {
		open = true;
		setTimeout(() => field?.focus());
	};
</script>

{#if open}
	<div>
		<label class="label" for="q_code">{$t('design.code')}</label>
		<textarea
			id="q_code"
			bind:this={field}
			bind:value={code}
			rows={Math.min(16, Math.max(5, (code ?? '').split('\n').length + 1))}
			maxlength="5000"
			class="input code h-auto py-3"
			placeholder={'for i in range(3):\n    print(i)'}
			spellcheck="false"
			autocapitalize="off"
			autocomplete="off"
			aria-describedby="code-hint"
			{onkeydown}
		></textarea>
		<p id="code-hint" class="text-secondary mt-1.5 text-[0.9375rem]">{$t('design.code_hint')}</p>
		<CodeBlock {code} class="mt-3" />
		<button
			type="button"
			class="link text-danger min-h-11"
			onclick={() => {
				code = null;
				open = false;
			}}>{$t('design.remove_code')}</button
		>
	</div>
{:else}
	<button type="button" class="link min-h-11 self-start" onclick={show}
		>+ {$t('design.add_code')}</button
	>
{/if}

<style>
	.code {
		overflow-x: auto;
		font-family: var(--font-code);
		font-size: 1rem;
		line-height: 1.55;
		white-space: pre;
	}
</style>
