<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { onMount } from 'svelte';
	import { getLocalization } from '$lib/i18n';
	import { clean_html } from '$lib/rich_text';

	interface Props {
		text?: string;
		label: string;
		large?: boolean;
		invalid?: boolean;
	}

	let { text = $bindable(''), label, large = false, invalid = false }: Props = $props();
	const { t } = getLocalization();

	let field: HTMLDivElement;
	let focused = $state(false);

	// Was das Feld zuletzt selbst gemeldet hat. Nur fremde Änderungen werden hineingeschrieben,
	// sonst spränge der Cursor bei jedem Buchstaben an den Anfang.
	let own_value: string | undefined;

	$effect(() => {
		const value = text ?? '';
		if (value === own_value) return;
		own_value = value;
		field.innerHTML = clean_html(value);
	});

	onMount(() => document.execCommand('styleWithCSS', false, 'false'));

	const update = () => {
		own_value = clean_html(field.innerHTML);
		text = own_value;
		// Browser lassen in leeren Feldern gern einen Zeilenumbruch stehen
		if (!own_value) field.innerHTML = '';
	};

	const insert = (value: string) => {
		document.execCommand('insertText', false, value.replace(/\s+/g, ' '));
	};

	const buttons = [
		{ command: 'bold', name: 'design.bold', sign: 'F', css: 'font-extrabold' },
		{ command: 'italic', name: 'design.italic', sign: 'K', css: 'italic' },
		{ command: 'strikeThrough', name: 'design.strike', sign: 'S', css: 'line-through' },
		{ command: 'superscript', name: 'design.superscript', sign: 'x²', css: '' },
		{ command: 'subscript', name: 'design.subscript', sign: 'x₂', css: '' }
	];
</script>

<div
	class="relative"
	onfocusin={() => (focused = true)}
	onfocusout={(e) => {
		if (!e.currentTarget.contains(e.relatedTarget as Node)) focused = false;
	}}
>
	<div
		bind:this={field}
		contenteditable="true"
		role="textbox"
		tabindex="0"
		aria-label={label}
		aria-invalid={invalid}
		class="input rich-text"
		class:rich-large={large}
		class:rich-invalid={invalid}
		oninput={update}
		onkeydown={(e) => {
			// Titel und Frage sind einzeilig, Umbrüche gingen beim Speichern verloren
			if (e.key === 'Enter' && !e.isComposing) e.preventDefault();
		}}
		onpaste={(e) => {
			e.preventDefault();
			insert(e.clipboardData?.getData('text/plain') ?? '');
		}}
		ondrop={(e) => e.preventDefault()}
	></div>
	{#if focused}
		<div
			class="bg-surface border-base absolute right-0 bottom-full z-10 mb-1 flex rounded-xl border p-1 shadow-lg"
			role="toolbar"
			aria-label={$t('design.format')}
		>
			{#each buttons as button}
				<button
					type="button"
					class="icon-btn {button.css}"
					aria-label={$t(button.name)}
					title={$t(button.name)}
					onmousedown={(e) => e.preventDefault()}
					onclick={() => {
						field.focus();
						document.execCommand(button.command);
						update();
					}}>{button.sign}</button
				>
			{/each}
		</div>
	{/if}
</div>

<style>
	.rich-text {
		height: auto;
		overflow-wrap: anywhere;
		white-space: pre-wrap;
		cursor: text;
		-webkit-user-select: text;
		user-select: text;
	}
	.rich-large {
		min-height: 5rem;
		padding: 0.75rem 1.125rem;
		font-family: var(--font-display);
		font-size: clamp(1.25rem, 5vw, 1.625rem);
		/* Nicht fett, sonst schaltet der Knopf „Fett“ in Browsern die Schrift aus statt an */
		font-weight: 500;
		line-height: 1.25;
	}
	.rich-text :global(b) {
		font-weight: 800;
	}
	.rich-invalid {
		border-color: var(--warning);
	}
</style>
