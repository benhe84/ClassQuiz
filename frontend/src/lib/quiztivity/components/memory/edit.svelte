<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { Memory } from '$lib/quiztivity/types';
	import { getLocalization } from '$lib/i18n';
	import { flip } from 'svelte/animate';

	const { t } = getLocalization();

	interface Props {
		data: Memory | undefined;
	}

	let { data = $bindable() }: Props = $props();
	let new_pair_data = $state({
		text_1: '',
		text_2: ''
	});

	if (!data) {
		data = {
			cards: []
		};
	}
	const arraymove = (arr: any[], fromI: number, toI: number) => {
		const el = arr[fromI];
		arr.splice(fromI, 1);
		arr.splice(toI, 0, el);
	};
	const move_card_left = (selected_slide: number) => {
		arraymove(data.cards, selected_slide, selected_slide - 1);
		data.cards = data.cards;
	};

	const move_card_right = (selected_slide: number) => {
		arraymove(data.cards, selected_slide, selected_slide + 1);
		data.cards = data.cards;
	};

	const add_card = () => {
		if (!new_pair_data.text_1 || !new_pair_data.text_2) {
			return;
		}
		const id = (Math.random() + 1).toString(36).substring(7);
		data.cards = [
			...data.cards,
			[
				{ id, text: new_pair_data.text_1 },
				{ id, text: new_pair_data.text_2 }
			]
		];
		new_pair_data = {
			text_1: '',
			text_2: ''
		};
	};

	// $: console.log(new_pair_data.text_1.replaceAll("\n", "7"))
</script>

<div class="grid items-start gap-5 sm:grid-cols-2 lg:grid-cols-3">
	<div class="card flex flex-col gap-4 p-5">
		<h2 class="section-title">{$t('quiztivity.memory.editor.add_card')}</h2>
		<textarea class="input" rows="2" aria-label="1" placeholder="1" bind:value={new_pair_data.text_1}></textarea>
		<textarea class="input" rows="2" aria-label="2" placeholder="2" bind:value={new_pair_data.text_2}></textarea>
		<button
			type="button"
			class="btn btn-primary"
			disabled={!new_pair_data.text_1 || !new_pair_data.text_2}
			onclick={add_card}>{$t('quiztivity.memory.editor.add_pair')}</button
		>
	</div>
	{#each data.cards as card_pair, i (card_pair[0].id)}
		<div class="card flex flex-col gap-4 p-5" animate:flip={{ duration: 200 }}>
			<div class="grid grid-cols-2 gap-2">
				{#each card_pair as card}
					<p class="bg-surface-2 grid min-h-20 place-items-center rounded-xl p-3 text-center font-semibold">
						{card.text}
					</p>
				{/each}
			</div>
			<div class="flex justify-end gap-1">
				<button type="button" class="icon-btn" aria-label={$t('quiztivity.editor.move_left')} disabled={i === 0} onclick={() => move_card_left(i)}><svg class="h-5 w-5 -rotate-90" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15l7-7 7 7" /></svg></button>
				<button type="button" class="icon-btn" aria-label={$t('quiztivity.editor.move_right')} disabled={i + 1 === data.cards.length} onclick={() => move_card_right(i)}><svg class="h-5 w-5 rotate-90" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 15l7-7 7 7" /></svg></button>
				<button type="button" class="icon-btn" aria-label={$t('words.delete')} onclick={() => (data.cards = data.cards.filter((_, index) => index !== i))}><svg class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 18L18 6M6 6l12 12" /></svg></button>
			</div>
		</div>
	{/each}
</div>
