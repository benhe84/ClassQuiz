<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { ElementTypes } from '$lib/quiz_types';
	import { onMount } from 'svelte';
	import { fade } from 'svelte/transition';
	import { getLocalization } from '$lib/i18n';

	const { t } = getLocalization();
	let { selected_element = $bindable() } = $props();
	const keybinding_list = {
		t: ElementTypes.Text,
		h: ElementTypes.Headline,
		r: ElementTypes.Rectangle,
		c: ElementTypes.Circle
		// "i": ElementTypes.Image
	};

	const keypress_listener = (key: KeyboardEvent) => {
		if (selected_element !== null) {
			return;
		}
		const sel_type = keybinding_list[key.key];
		if (sel_type) {
			selected_element = sel_type;
		} else if (key.code === 'Escape') {
			selected_element = undefined;
		}
	};

	onMount(() => {
		document.body.addEventListener('keydown', keypress_listener);
	});
	const element_list: Array<{
		name: string;
		description: string;
		type: ElementTypes;
		icon: string | undefined;
		shortcut: string;
	}> = [
		{
			name: $t('editor.slide.headline'),
			description: $t('editor.slide.headline_description'),
			type: ElementTypes.Headline,
			icon: undefined,
			shortcut: 'h'
		},
		{
			name: $t('editor.slide.text'),
			description: $t('editor.slide.text_description'),
			type: ElementTypes.Text,
			icon: undefined,
			shortcut: 't'
		},
		{
			name: $t('editor.slide.rectangle'),
			description: $t('editor.slide.rectangle_description'),
			type: ElementTypes.Rectangle,
			icon: undefined,
			shortcut: 'r'
		},
		{
			name: 'Circle',
			description: 'Just a circle',
			type: ElementTypes.Circle,
			icon: undefined,
			shortcut: 'c'
		}
	];
</script>

<div
	class="bg-surface border-base border rounded-xl p-4 shadow-[0_8px_24px_var(--shadow)] h-fit w-72 max-w-[80vw] self-end p-2"
	transition:fade|global={{ duration: 100 }}
>
	<ul>
		{#each element_list as el}
			<li>
				<button
					type="button"
					class="hover:bg-surface-2 flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left"
					onclick={() => {
						selected_element = el.type;
					}}
				>
					<span class="flex-1">
						<span class="block font-bold">{el.name}</span>
						<span class="text-secondary block text-[0.9375rem]">{el.description}</span>
					</span>
					<kbd>{el.shortcut}</kbd>
				</button>
			</li>
		{/each}
	</ul>
</div>
