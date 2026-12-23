<!--
SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
SPDX-License-Identifier: MPL-2.0
-->

<script lang="ts">
	import ControllerCodeDisplay from '$lib/components/controller/code.svelte';
	import { getLocalization } from '$lib/i18n';
	import { fade, scale } from 'svelte/transition';
	import { SocketGameControls } from '$lib/play/admin/socket_game_controls.ts';
	import type { GameState } from '$lib/play/admin/game_state';

	interface Props {
		game_pin: string;
		game_state: GameState;
		socket_game_controls: SocketGameControls;
		cqc_code: string;
	}

	let {
		game_pin,
		game_state = $bindable(),
		socket_game_controls,
		cqc_code = $bindable()
	}: Props = $props();

	let fullscreen_open = $state(false);
	const { t } = getLocalization();

	if (cqc_code === 'null') cqc_code = null;

	let player_count = $derived(game_state.players.length);
</script>

<div class="mx-auto flex w-full max-w-7xl flex-1 flex-col gap-10 px-6 py-8 lg:px-10">
	<div class="grid items-center gap-10 lg:grid-cols-[auto_1fr] lg:gap-16">
		<button
			onclick={() => (fullscreen_open = true)}
			class="justify-self-center rounded-3xl bg-white p-5 transition hover:bg-[#dde0ee]"
			aria-label={$t('design.enlarge')}
			title={$t('design.enlarge')}
		>
			<img alt="QR-Code" src="/api/v1/utils/qr/{game_pin}" class="h-56 w-56 object-contain lg:h-72 lg:w-72" />
		</button>

		<div class="flex flex-col gap-3 text-center lg:text-left">
			<p class="text-secondary text-2xl lg:text-3xl">
				{$t('design.go_to')}
				<strong class="text-white"
					>{window.location.host === 'classquiz.de'
						? 'cquiz.de'
						: `${window.location.host}/play`}</strong
				>
			</p>
			<p class="text-secondary text-2xl">{$t('words.game_pin')}</p>
			<p
				class="font-display text-[clamp(4.5rem,13vw,11rem)] leading-[0.9] font-extrabold tracking-[-0.02em] tabular-nums select-all"
			>
				{game_pin}
			</p>
			{#if cqc_code}
				<div class="mt-4 flex flex-wrap items-center gap-4">
					<p class="text-secondary text-lg">{$t('play_page.join_by_entering_code')}</p>
					<ControllerCodeDisplay code={cqc_code} />
				</div>
			{/if}
		</div>
	</div>

	<div class="bg-surface flex flex-1 flex-col gap-6 rounded-3xl p-6 lg:p-8">
		<div class="flex flex-wrap items-center justify-between gap-4">
			<p class="text-2xl font-bold" role="status">
				{player_count === 1
					? $t('play_page.players_waiting', { count: player_count })
					: $t('play_page.players_waiting_plural', { count: player_count })}
			</p>
			<button
				disabled={player_count < 1}
				onclick={() => socket_game_controls.start_game()}
				class="btn btn-ink btn-lg min-h-15 px-9 text-xl"
			>
				{$t('admin_page.start_game')}
			</button>
		</div>

		{#if player_count > 0}
			<ul class="flex flex-wrap gap-3">
				{#each game_state.players as player (player.username)}
					<li in:scale={{ duration: 200, start: 0.8 }}>
						<button
							onclick={() =>
								socket_game_controls.kick_player(player.username, game_state.players)}
							class="bg-surface-2 rounded-xl px-5 py-3 text-xl font-bold transition hover:bg-[#ff7a8a] hover:text-[#14183a] hover:line-through"
							title={$t('design.kick', { name: player.username })}
						>
							{player.username}
						</button>
					</li>
				{/each}
			</ul>
			<p class="text-muted mt-auto">{$t('design.kick_hint')}</p>
		{:else}
			<p class="text-secondary text-xl">{$t('design.nobody')}</p>
		{/if}
	</div>
</div>

{#if fullscreen_open}
	<button
		class="fixed inset-0 z-50 grid cursor-pointer place-items-center bg-[rgba(13,16,38,0.92)] p-6"
		transition:fade|global={{ duration: 80 }}
		onclick={() => (fullscreen_open = false)}
		aria-label={$t('words.close')}
	>
		<img
			alt="QR-Code"
			src="/api/v1/utils/qr/{game_pin}"
			class="h-[min(85vh,85vw)] w-[min(85vh,85vw)] rounded-3xl bg-white object-contain p-8"
		/>
	</button>
{/if}
