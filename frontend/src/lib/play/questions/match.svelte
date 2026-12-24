<!--
SPDX-FileCopyrightText: 2026 benhe84

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { getLocalization } from '$lib/i18n';
	import RichText from '$lib/components/RichText.svelte';

	interface Props {
		terms: string[];
		options: string[];
		given?: string[];
		disabled?: boolean;
	}

	let { terms, options, given = $bindable([]), disabled = false }: Props = $props();
	const { t } = getLocalization();

	// Es wird die Stelle gemerkt, denn zwei Erklärungen können gleich lauten
	let picked: (number | null)[] = $state(terms.map(() => null));
	let active = $state(0);

	const update = () => (given = picked.map((p) => (p === null ? '' : options[p])));

	const choose_term = (i: number) => {
		picked[i] = null;
		active = i;
		update();
	};
	const choose_option = (o: number) => {
		picked[active] = o;
		update();
		const next = [...terms.keys()].map((n) => (active + n) % terms.length);
		active = next.find((i) => picked[i] === null) ?? active;
	};
</script>

<div class="flex flex-col gap-5">
	<ul class="flex flex-col gap-2">
		{#each terms as term, i}
			<li>
				<button
					type="button"
					class="term"
					class:active={!disabled && i === active && picked[i] === null}
					aria-pressed={i === active}
					{disabled}
					onclick={() => choose_term(i)}
				>
					<span class="text-lg font-bold"><RichText text={term} plain /></span>
					{#if picked[i] === null}
						<span class="open-slot">{i === active && !disabled ? $t('design.match_pick') : '…'}</span>
					{:else}
						<span class="chosen"><RichText text={options[picked[i]]} plain /></span>
					{/if}
				</button>
			</li>
		{/each}
	</ul>
	{#if !disabled}
		<ul class="flex flex-col gap-2" aria-label={$t('design.match_options')}>
			{#each options as option, o}
				{#if !picked.includes(o)}
					<li>
						<button type="button" class="option" onclick={() => choose_option(o)}>
							<RichText text={option} plain />
						</button>
					</li>
				{/if}
			{/each}
		</ul>
	{/if}
</div>

<style>
	.term,
	.option {
		display: block;
		width: 100%;
		min-height: 3.25rem;
		border-radius: 0.875rem;
		padding: 0.6rem 1rem;
		text-align: left;
		overflow-wrap: anywhere;
	}
	.term {
		display: grid;
		grid-template-columns: minmax(0, 2fr) minmax(0, 3fr);
		align-items: center;
		gap: 0.75rem;
		border: 2px solid var(--field);
		background-color: #fff;
		color: #14183a;
	}
	.active {
		box-shadow: 0 0 0 3px var(--link);
	}
	.open-slot {
		opacity: 0.8;
	}
	.chosen {
		border-radius: 0.5rem;
		background-color: #5b50e0;
		padding: 0.35rem 0.7rem;
		color: #fff;
		font-weight: 600;
	}
	.option {
		background-color: #ffb020;
		color: #14183a;
		font-size: 1.0625rem;
		font-weight: 600;
	}
</style>
