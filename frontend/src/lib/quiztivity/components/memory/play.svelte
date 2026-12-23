<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import type { Memory, MemoryCard } from '$lib/quiztivity/types';
	import { getLocalization } from '$lib/i18n';
	import Logo from '$lib/components/Logo.svelte';

	const { t } = getLocalization();
	interface Props {
		data: Memory | undefined;
	}

	let { data }: Props = $props();

	const shuffle = <Type,>(a: Array<Type>): Array<Type> => {
		for (let i = a.length - 1; i > 0; i--) {
			const j = Math.floor(Math.random() * (i + 1));
			[a[i], a[j]] = [a[j], a[i]];
		}
		return a;
	};

	let card_opened = $state({});

	const get_all_cards_as_single_array = (): MemoryCard[] => {
		let final_arr: MemoryCard[] = [];
		for (let i = 0; i < data.cards.length; i++) {
			const pair = data.cards[i];
			for (let c = 0; c < pair.length; c++) {
				final_arr.push({ ...pair[c], id: `${i}:${c}` });
				card_opened[`${i}:${c}`] = false;
			}
		}
		return final_arr;
	};

	const all_cards_array: MemoryCard[] = get_all_cards_as_single_array();

	const random_card_order = shuffle(all_cards_array);

	const found_cards: string[] = [];
	let opened_active_cards: string[] = [];
	let try_count = $state(0);
	let game_finished = false;
	const flip_card = (id: string) => {
		if (found_cards.includes(id) || game_finished) {
			return;
		}
		card_opened[id] = true;
		opened_active_cards.push(id);

		if (opened_active_cards.length === 2) {
			const [pair_1_id, card_1_id] = opened_active_cards[0].split(':');
			if (!pair_1_id || !card_1_id) {
				throw "Mustn't happen";
			}
			const [pair_2_id, card_2_id] = opened_active_cards[1].split(':');
			if (!pair_2_id || !card_2_id) {
				throw "Mustn't happen";
			}
			if (pair_2_id === pair_1_id) {
				found_cards.push(opened_active_cards[0]);
				found_cards.push(opened_active_cards[1]);
				opened_active_cards = [];
			}
		}
		if (opened_active_cards.length === 3) {
			card_opened[opened_active_cards[0]] = false;
			card_opened[opened_active_cards[1]] = false;
			opened_active_cards.splice(0, 2);
			try_count += 1;
		}
		game_finished = random_card_order.length === found_cards.length;
	};
</script>

<div class="flex flex-col gap-5">
	<p class="text-secondary text-center text-lg" role="status">
		{$t('quiztivity.play.memory.try_count', { try_count })}
	</p>
	<div class="grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-6">
		{#each random_card_order as card}
			<button
				class="grid aspect-square place-items-center rounded-2xl p-3 text-lg font-bold transition {card_opened[
					card.id
				]
					? 'bg-surface border-base border-2'
					: 'bg-primary hover:bg-primary-hover text-white'}"
				onclick={() => {
					flip_card(card.id);
				}}
			>
				{#if card_opened[card.id]}
					<span class="[overflow-wrap:anywhere]">{card.text}</span>
				{:else}
					<Logo size={44} wordmark={false} />
				{/if}
			</button>
		{/each}
	</div>
</div>
