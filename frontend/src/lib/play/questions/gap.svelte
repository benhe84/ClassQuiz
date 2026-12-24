<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import GapText from '$lib/components/GapText.svelte';
	import RichText from '$lib/components/RichText.svelte';

	interface Props {
		parts: string[];
		/** null: Die Wörter werden eingetippt */
		words: string[] | null;
		is_code?: boolean;
		given?: string[];
		disabled?: boolean;
	}

	let { parts, words, is_code = false, given = $bindable([]), disabled = false }: Props = $props();
	const { t } = getLocalization();

	const count = parts.length - 1;
	let picked: (number | null)[] = $state(Array(count).fill(null));
	let typed: string[] = $state(Array(count).fill(''));
	let active = $state(0);

	const update = () =>
		(given = words ? picked.map((p) => (p === null ? '' : words[p])) : [...typed]);

	const choose_gap = (i: number) => {
		picked[i] = null;
		active = i;
		update();
	};
	const choose_word = (w: number) => {
		picked[active] = w;
		update();
		const next = [...Array(count).keys()].map((n) => (active + n) % count);
		active = next.find((i) => picked[i] === null) ?? active;
	};
</script>

<div class="flex flex-col gap-6">
	<GapText {parts} {is_code} class="text-xl">
		{#snippet gap(i)}{#if words}<button
					type="button"
					class="slot"
					class:active={!disabled && i === active && picked[i] === null}
					class:full={picked[i] !== null}
					aria-label="{$t('design.gap')} {i + 1}{picked[i] === null ? '' : `: ${words[picked[i]]}`}"
					aria-pressed={i === active}
					{disabled}
					onclick={() => choose_gap(i)}
					>{#if picked[i] === null}{i + 1}{:else}<RichText
							text={words[picked[i]]}
							plain
						/>{/if}</button
				>{:else}<input
					type="text"
					class="typed"
					bind:value={typed[i]}
					oninput={update}
					aria-label="{$t('design.gap')} {i + 1}"
					style="width: {Math.max(6, typed[i].length + 2)}ch"
					autocomplete="off"
					autocapitalize="off"
					spellcheck="false"
					{disabled}
				/>{/if}{/snippet}
	</GapText>
	{#if words && !disabled}
		<ul class="flex flex-wrap gap-2.5" aria-label={$t('design.gap_words')}>
			{#each words as word, w}
				{#if !picked.includes(w)}
					<li>
						<button
							type="button"
							class="word"
							class:is-code={is_code}
							disabled={!picked.includes(null)}
							onclick={() => choose_word(w)}><RichText text={word} plain /></button
						>
					</li>
				{/if}
			{/each}
		</ul>
	{/if}
</div>

<style>
	.slot,
	.typed {
		margin: 0.15rem 0.2rem;
		min-height: 2.75rem;
		border: 2px solid var(--field);
		border-radius: 0.75rem;
		background-color: #fff;
		padding: 0.1rem 0.75rem;
		color: #14183a;
		font: inherit;
		font-weight: 700;
		line-height: 1.4;
		vertical-align: middle;
	}
	.typed {
		max-width: 100%;
		box-sizing: content-box;
	}
	.slot {
		min-width: 5rem;
	}
	.slot:not(.full) {
		border-style: dashed;
	}
	.full {
		border-color: #5b50e0;
		background-color: #5b50e0;
		color: #fff;
	}
	.active {
		box-shadow: 0 0 0 3px var(--link);
	}
	.word {
		min-height: 3.25rem;
		border-radius: 0.875rem;
		background-color: #ffb020;
		padding: 0.5rem 1.1rem;
		color: #14183a;
		font-size: 1.125rem;
		font-weight: 700;
	}
	.word:disabled {
		opacity: 0.45;
	}
	.is-code {
		font-family: var(--font-code);
	}
</style>
