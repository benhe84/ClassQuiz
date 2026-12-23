<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)

SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import { fly } from 'svelte/transition';
	import { getLocalization } from '$lib/i18n';
	import { PopoverTypes } from './smalltop';

	const { t } = getLocalization();

	interface Props {
		open?: boolean;
		type: PopoverTypes;
		data?: undefined | { game_pin: number | string; game_id: string } | string;
	}

	let { open = $bindable(false), type, data = undefined }: Props = $props();
</script>

{#if open}
	<div
		class="pointer-events-none fixed inset-x-0 bottom-4 z-[60] flex justify-center pr-16 sm:pr-0"
		transition:fly|global={{ y: 100 }}
	>
		<div
			class="bg-surface border-base pointer-events-auto mx-4 flex w-full max-w-md items-center gap-3 rounded-2xl border py-3 pr-2 pl-5 shadow-[0_8px_24px_var(--shadow)]"
			role="alert"
		>
			<div class="flex-1">
				{#if type === PopoverTypes.Copy}
					{$t('components.popover.copied_to_clipboard')}
				{:else if type === PopoverTypes.GameInLobby}A game is currently in the lobby. Click <a
						class="underline"
						href="/remote?game_pin={data.game_pin}&game_id={data.game_id}">here</a
					> to join as a remote.
				{:else if type === PopoverTypes.Generic}
					{@html data}
				{:else}
					<p>Error!!!</p>
				{/if}
			</div>
			<button
				type="button"
				class="icon-btn"
				data-dismiss-target="#toast-default"
				aria-label="Close"
				onclick={() => {
					open = false;
				}}
			>
				<span class="sr-only">{$t('words.close')}</span>
				<svg
					aria-hidden="true"
					class="w-5 h-5"
					fill="currentColor"
					viewBox="0 0 20 20"
					xmlns="http://www.w3.org/2000/svg"
				>
					<path
						fill-rule="evenodd"
						d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
						clip-rule="evenodd"
					/>
				</svg>
			</button>
		</div>
	</div>
{/if}
