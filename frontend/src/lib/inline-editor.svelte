<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { run } from 'svelte/legacy';

	import {
		BalloonEditor,
		Essentials,
		Autoformat,
		Bold,
		Italic,
		Paragraph,
		TextTransformation,
		Superscript,
		Subscript,
		Strikethrough
	} from 'ckeditor5';
	import 'ckeditor5/ckeditor5.css';

	const triggerChange = () => {
		text = editor.getData();
	};

	import { onMount } from 'svelte';
	interface Props {
		// import Autoformat from "@ckeditor/ckeditor5-autoformat/src/autoformat"
		text?: string;
		large?: boolean;
		invalid?: boolean;
	}

	let { text = $bindable(''), large = false, invalid = false }: Props = $props();

	let html_el = $state();

	run(() => {
		text = text.replace('<p>', '').replace('</p>', '');
	});
	let editor;
	onMount(() => {
		class Editor extends BalloonEditor {
			static builtinPlugins = [
				Essentials,
				Autoformat,
				Bold,
				Italic,
				Paragraph,
				TextTransformation,
				Strikethrough,
				Subscript,
				Superscript
			];

			static defaultConfig = {
				language: 'en'
			};
		}
		// BalloonEditor.builtinPlugins = [Strikethrough]
		Editor.create(html_el, {
			licenseKey: 'GPL',
			// plugins: [Strikethrough],
			config: {
				enterMode: BalloonEditor.ENTER_DIV,
				shiftEnterMode: BalloonEditor.ENTER_BR
			},
			toolbar: [
				'bold',
				'italic',
				'strikethrough',
				'superscript',
				'subscript',
				'|',
				'undo',
				'redo'
			]
		})
			.then((newEditor) => {
				editor = newEditor;
				editor.setData(text);
				editor.model.document.on('change:data', () => {
					triggerChange();
				});
			})
			.catch((error) => {
				console.error('There was a problem initializing the editor.', error);
			});
	});
</script>

<div class="rich-text" class:rich-large={large} class:rich-invalid={invalid}>
	<div bind:this={html_el} contenteditable="true" class="input"></div>
</div>

<style>
	:global(.ck-powered-by) {
		display: none;
	}
	.rich-text :global(.input) {
		color: var(--text-primary) !important;
		font-family: var(--font-sans) !important;
		padding: 0.5rem 0.875rem !important;
		height: auto;
		border-color: var(--field) !important;
		border-radius: 0.75rem !important;
		overflow-wrap: anywhere;
	}
	.rich-text :global(.input > p) {
		margin: 0.25rem 0;
	}
	.rich-large :global(.input) {
		min-height: 5rem;
		padding: 0.75rem 1.125rem !important;
		font-family: var(--font-display) !important;
		font-size: clamp(1.25rem, 5vw, 1.625rem);
		font-weight: 700;
		line-height: 1.25;
	}
	.rich-invalid :global(.input) {
		border-color: var(--warning) !important;
	}
</style>
